"""Thống kê latency từ transcript JSONL (bài nâng cao C). Thuần Python, không import Pipecat.

Dòng ``role=config`` ghi cấu hình của phiên, dòng ``role=latency`` ghi số đo từng lượt
(xem observers.py). Các phiên cùng cấu hình được gộp lại để so sánh khi tuning.
"""

from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path

from .config import AgentConfig
from .transcript import read_transcript

UNKNOWN_CONFIG = "(không rõ cấu hình)"


def config_label(cfg: AgentConfig) -> str:
    """Nhãn cấu hình ghi vào transcript. Chỉ gồm tham số tuning, không có key."""
    return (
        f"llm={cfg.model_for('llm') or cfg.llm_provider} stt={cfg.model_for('stt')} "
        f"tts={cfg.model_for('tts') or cfg.tts_provider} voice={cfg.tts_voice} "
        f"speed={cfg.tts_speed} vad_stop={cfg.vad_stop_secs} vad_conf={cfg.vad_confidence} "
        f"smart_turn={cfg.smart_turn_stop_secs} "
        f"max_tokens={cfg.llm_max_tokens} temp={cfg.llm_temperature} "
        f"top_k={cfg.kb_top_k} min_score={cfg.kb_min_score} interrupt={cfg.allow_interruptions}"
    )


def mean(values: list[float]) -> float:
    return sum(values) / len(values)


def percentile(values: list[float], pct: float) -> float:
    """Nearest-rank: giá trị nhỏ nhất mà ít nhất ``pct``% số đo không vượt quá."""
    if not values:
        raise ValueError("Cần ít nhất một số đo")
    ordered = sorted(values)
    return ordered[max(1, math.ceil(pct / 100 * len(ordered))) - 1]


@dataclass
class LatencyGroup:
    config: str
    sessions: set[str] = field(default_factory=set)
    latency: list[float] = field(default_factory=list)
    after_turn_end: list[float] = field(default_factory=list)
    ttfb: dict[str, list[float]] = field(default_factory=dict)


def summarize(paths: Iterable[Path]) -> list[LatencyGroup]:
    """Gộp số đo theo cấu hình, giữ thứ tự xuất hiện. Phiên không có số đo bị bỏ qua."""
    groups: dict[str, LatencyGroup] = {}
    for path in paths:
        label = UNKNOWN_CONFIG
        for record in read_transcript(path):
            if record["role"] == "config":
                label = record["config"]
            elif record["role"] == "latency":
                group = groups.setdefault(label, LatencyGroup(label))
                group.sessions.add(record["session"])
                group.latency.append(record["latency_s"])
                group.after_turn_end.append(record["after_turn_end_s"])
                for service, values in record.get("ttfb_s", {}).items():
                    group.ttfb.setdefault(service, []).extend(values)
    return list(groups.values())


def format_group(group: LatencyGroup) -> str:
    def row(name: str, values: list[float]) -> str:
        return (
            f"  {name:<30} TB {mean(values):.2f}s   p90 {percentile(values, 90):.2f}s   "
            f"({len(values)} số đo)"
        )

    lines = [
        group.config,
        f"  {len(group.sessions)} phiên, {len(group.latency)} lượt",
        row("Ngừng nói → bot nói", group.latency),
        row("Chốt hết lượt → bot nói", group.after_turn_end),
    ]
    lines += [row(f"TTFB {name}", values) for name, values in sorted(group.ttfb.items())]
    return "\n".join(lines)
