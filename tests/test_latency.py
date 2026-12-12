from __future__ import annotations

import pytest
from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    MetricsFrame,
    UserStoppedSpeakingFrame,
    VADUserStartedSpeakingFrame,
    VADUserStoppedSpeakingFrame,
)
from pipecat.metrics.metrics import TTFBMetricsData
from pipecat.observers.base_observer import FramePushed
from pipecat.processors.frame_processor import FrameDirection

from voice_agent.cli import main
from voice_agent.config import load_config
from voice_agent.latency import UNKNOWN_CONFIG, config_label, percentile, summarize
from voice_agent.observers import LatencyObserver, service_kind
from voice_agent.transcript import TranscriptLogger, read_transcript


class Rig:
    """Đẩy frame vào observer với đồng hồ giả."""

    def __init__(self, log_dir):
        self.log = TranscriptLogger("s1", log_dir)
        self.clock = 0.0
        self.observer = LatencyObserver(self.log, now=lambda: self.clock)

    async def push(self, at, frame, direction=FrameDirection.DOWNSTREAM):
        self.clock = at
        await self.observer.on_push_frame(FramePushed(None, None, frame, direction, 0))

    async def user_turn(self, silence_at, turn_end_at, stop_secs=0.2):
        await self.push(silence_at - 1, VADUserStartedSpeakingFrame())
        vad_at = silence_at + stop_secs
        await self.push(vad_at, VADUserStoppedSpeakingFrame(stop_secs=stop_secs, timestamp=vad_at))
        await self.push(turn_end_at, UserStoppedSpeakingFrame())

    @property
    def records(self):
        return read_transcript(self.log.path) if self.log.path.exists() else []


@pytest.fixture
def rig(tmp_path):
    return Rig(tmp_path)


def ttfb(processor, value):
    return MetricsFrame(data=[TTFBMetricsData(processor=processor, value=value)])


async def test_measures_from_real_silence_and_from_turn_end(rig):
    await rig.user_turn(silence_at=10.0, turn_end_at=10.7, stop_secs=0.2)
    await rig.push(10.9, ttfb("OpenAILLMService#0", 0.4))
    await rig.push(11.2, ttfb("OpenAILLMService#0", 0.3))
    await rig.push(11.5, BotStartedSpeakingFrame())
    [record] = rig.records
    assert record["role"] == "latency"
    assert record["latency_s"] == pytest.approx(1.5)
    assert record["after_turn_end_s"] == pytest.approx(0.8)
    assert record["ttfb_s"] == {"LLM": [0.4, 0.3]}


async def test_greeting_is_not_measured(rig):
    await rig.push(1.0, BotStartedSpeakingFrame())
    assert rig.records == []


async def test_upstream_copy_is_not_counted_twice(rig):
    await rig.user_turn(10.0, 10.5)
    await rig.push(11.0, BotStartedSpeakingFrame(), FrameDirection.UPSTREAM)
    await rig.push(11.0, BotStartedSpeakingFrame())
    assert len(rig.records) == 1


async def test_resuming_speech_restarts_the_measurement(rig):
    await rig.user_turn(10.0, 10.5)
    await rig.user_turn(13.0, 13.5)
    await rig.push(14.0, BotStartedSpeakingFrame())
    assert [r["latency_s"] for r in rig.records] == [pytest.approx(1.0)]


async def test_zero_ttfb_and_other_processors_are_ignored(rig):
    await rig.user_turn(10.0, 10.5)
    await rig.push(10.6, ttfb("OpenAITTSService#0", 0.0))
    await rig.push(10.6, ttfb("SmartTurnAnalyzer#0", 0.1))
    await rig.push(11.0, BotStartedSpeakingFrame())
    assert rig.records[0]["ttfb_s"] == {}


def test_service_kind_matches_services_in_use():
    assert service_kind("OpenAIRealtimeTTSService#0") == "TTS"
    assert service_kind("DeepgramSTTService#1") == "STT"
    assert service_kind("SOXRAudioResampler#0") is None


def test_percentile_is_nearest_rank():
    assert percentile([float(i) for i in range(1, 11)], 90) == 9.0
    assert percentile([2.0], 90) == 2.0
    with pytest.raises(ValueError):
        percentile([], 90)


def _session(log_dir, name, config, latencies):
    log = TranscriptLogger(name, log_dir)
    if config:
        log.write_event("config", config=config)
    log.write("user", "câu hỏi")
    for value in latencies:
        log.write_event(
            "latency", latency_s=value, after_turn_end_s=value / 2, ttfb_s={"LLM": [0.3]}
        )
    return log.path


def test_summary_groups_sessions_by_config(tmp_path):
    paths = [
        _session(tmp_path, "a", "vad=0.2", [1.0, 2.0]),
        _session(tmp_path, "b", "vad=0.8", [3.0]),
        _session(tmp_path, "c", "vad=0.2", [3.0]),
        _session(tmp_path, "d", None, [4.0]),
        _session(tmp_path, "e", "vad=1.0", []),
    ]
    groups = {g.config: g for g in summarize(paths)}
    assert set(groups) == {"vad=0.2", "vad=0.8", UNKNOWN_CONFIG}
    assert groups["vad=0.2"].latency == [1.0, 2.0, 3.0]
    assert groups["vad=0.2"].sessions == {"a", "c"}


def test_config_label_has_tuning_values_but_no_key(base_env):
    cfg = load_config({**base_env, "VAD_STOP_SECS": "0.8"})
    assert "vad_stop=0.8" in config_label(cfg)
    assert base_env["OPENAI_API_KEY"] not in config_label(cfg)


def test_cli_expands_glob_and_prints_mean_and_p90(tmp_path, capsys):
    _session(tmp_path, "a", "vad=0.2", [1.0, 2.0])
    assert main(["latency", str(tmp_path / "transcript-*.jsonl")]) == 0
    out = capsys.readouterr().out
    assert "TB 1.50s" in out and "p90 2.00s" in out


def test_cli_without_data_fails_clearly(tmp_path, capsys):
    assert main(["latency", str(tmp_path / "*.jsonl")]) == 1
    assert "Chưa có số đo" in capsys.readouterr().out
