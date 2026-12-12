"""Observer Pipecat đo latency mỗi lượt hỏi đáp (bài nâng cao C).

Trục thời gian của một lượt::

    ngừng nói ──VAD chờ im lặng──► VADUserStopped ──STT + smart-turn──► UserStopped ──LLM + TTS──► BotStarted
    └───────────────────────────────── latency_s ────────────────────────────────────────────────┘
                                                                        └──── after_turn_end_s ────┘

``latency_s`` là thứ người dùng cảm nhận. Chỉ đo từ ``UserStoppedSpeakingFrame`` thì bỏ sót thời
gian chờ VAD, nên đổi ``VAD_STOP_SECS`` sẽ không thấy khác biệt.
"""  # noqa: E501

from __future__ import annotations

import time
from collections.abc import Callable

from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    MetricsFrame,
    UserStoppedSpeakingFrame,
    VADUserStartedSpeakingFrame,
    VADUserStoppedSpeakingFrame,
)
from pipecat.metrics.metrics import TTFBMetricsData
from pipecat.observers.base_observer import BaseObserver, FramePushed
from pipecat.processors.frame_processor import FrameDirection

from .transcript import TranscriptLogger


def service_kind(processor: str) -> str | None:
    """``OpenAISTTService#0`` -> ``STT``. Trả về None nếu không phải STT/LLM/TTS."""
    return next((kind for kind in ("STT", "LLM", "TTS") if f"{kind}Service" in processor), None)


class LatencyObserver(BaseObserver):
    """Ghi một dòng ``role=latency`` vào transcript mỗi khi bot bắt đầu trả lời người dùng.

    Câu chào không được tính vì không có lượt nói nào của người dùng đứng trước.
    """

    def __init__(self, transcript: TranscriptLogger, now: Callable[[], float] = time.time):
        super().__init__(observe_every_push=False)
        self._transcript = transcript
        self._now = now
        self._reset()

    def _reset(self) -> None:
        self._silence_at: float | None = None
        self._turn_end_at: float | None = None
        self._ttfb: dict[str, list[float]] = {}

    async def on_push_frame(self, data: FramePushed) -> None:
        # Frame broadcast đi cả hai chiều; chỉ tính một chiều để không đếm đôi.
        if data.direction != FrameDirection.DOWNSTREAM:
            return
        frame = data.frame
        if isinstance(frame, VADUserStartedSpeakingFrame):
            self._reset()  # người dùng nói tiếp hoặc ngắt lời: lượt đang đo không còn giá trị
        elif isinstance(frame, VADUserStoppedSpeakingFrame):
            self._silence_at = frame.timestamp - frame.stop_secs
        elif isinstance(frame, UserStoppedSpeakingFrame):
            self._turn_end_at = self._now()
        elif isinstance(frame, MetricsFrame):
            self._collect_ttfb(frame)
        elif isinstance(frame, BotStartedSpeakingFrame):
            self._finish()

    def _collect_ttfb(self, frame: MetricsFrame) -> None:
        for item in frame.data:
            # Pipecat gửi TTFB = 0 lúc khởi động, không phải số đo.
            if isinstance(item, TTFBMetricsData) and item.value > 0:
                kind = service_kind(item.processor)
                if kind:
                    self._ttfb.setdefault(kind, []).append(round(item.value, 3))

    def _finish(self) -> None:
        if self._silence_at is not None and self._turn_end_at is not None:
            now = self._now()
            self._transcript.write_event(
                "latency",
                latency_s=round(now - self._silence_at, 3),
                after_turn_end_s=round(now - self._turn_end_at, 3),
                ttfb_s=self._ttfb,
            )
        self._reset()
