"""Smoke test phần Pipecat: dựng service và context mà không cần mạng hay mic.

Fail ở đây thường do (1) đổi provider mà chưa cập nhật services.py, hoặc
(2) nâng version Pipecat làm đổi API.
"""

from __future__ import annotations

import httpx
import pytest

from voice_agent.cli import ping_provider
from voice_agent.config import ConfigError, load_config
from voice_agent.prompts import build_system_prompt
from voice_agent.services import (
    build_llm,
    build_stt,
    build_tts,
    build_turn_strategies,
    build_vad,
)
from voice_agent.tools import SEARCH_KNOWLEDGE, knowledge_tool_schema, make_knowledge_handler


def test_bot_module_imports():
    import voice_agent.bot as bot

    assert callable(bot.bot)


@pytest.mark.parametrize(
    ("overrides", "stt_cls", "llm_cls", "tts_cls"),
    [
        ({}, "OpenAISTTService", "OpenAILLMService", "OpenAIRealtimeTTSService"),
        (
            {
                "LLM_PROVIDER": "anthropic",
                "ANTHROPIC_API_KEY": "sk-ant-test",
                "STT_PROVIDER": "deepgram",
                "DEEPGRAM_API_KEY": "dg-test",
                "STT_MODEL": "",
                "TTS_PROVIDER": "cartesia",
                "CARTESIA_API_KEY": "ck-test",
                "TTS_MODEL": "",
                "TTS_VOICE": "71a7ad14-091c-4e8e-a314-022ece01c121",
            },
            "DeepgramSTTService",
            "AnthropicLLMService",
            "CartesiaTTSService",
        ),
        (
            {
                "OPENAI_API_KEY": "",
                "GEMINI_API_KEY": "gemini-test",
                "LLM_PROVIDER": "gemini",
                "STT_PROVIDER": "gemini",
                "TTS_PROVIDER": "gemini",
                "TTS_VOICE": "Kore",
                "TTS_INSTRUCTIONS": "Giọng ấm",
            },
            "GeminiSTTService",
            "GoogleLLMService",
            "GeminiTTSService",
        ),
    ],
)
def test_service_factory(base_env, overrides, stt_cls, llm_cls, tts_cls):
    cfg = load_config({**base_env, **overrides})
    cfg.validate()
    assert type(build_stt(cfg)).__name__ == stt_cls
    assert type(build_llm(cfg, build_system_prompt(cfg))).__name__ == llm_cls
    assert type(build_tts(cfg)).__name__ == tts_cls
    assert build_vad(cfg) is not None


def test_openai_compatible_base_url(base_env):
    cfg = load_config({**base_env, "LLM_BASE_URL": "http://localhost:11434/v1"})
    llm = build_llm(cfg, "x")
    assert "localhost:11434" in str(llm._client.base_url)


def test_tool_registers_on_llm(base_env):
    from voice_agent.knowledge import KnowledgeBase

    cfg = load_config(base_env)
    llm = build_llm(cfg, "x")
    kb = KnowledgeBase.from_file(cfg.knowledge_path)
    llm.register_function(SEARCH_KNOWLEDGE, make_knowledge_handler(kb, cfg))
    assert llm.has_function(SEARCH_KNOWLEDGE)
    assert knowledge_tool_schema().name == SEARCH_KNOWLEDGE


async def test_tool_handler_returns_result(base_env):
    from voice_agent.knowledge import KnowledgeBase

    cfg = load_config(base_env)
    kb = KnowledgeBase.from_file(cfg.knowledge_path)
    captured = {}

    class Params:
        arguments = {"query": "câu hỏi"}

        @staticmethod
        async def result_callback(result):
            captured.update(result)

    await make_knowledge_handler(kb, cfg)(Params())
    assert captured["found"] is True


def test_system_prompt_enforces_voice_and_grounding(base_env):
    prompt = build_system_prompt(load_config({**base_env, "AGENT_NAME": "Mai"}))
    assert "Mai" in prompt
    assert SEARCH_KNOWLEDGE in prompt
    assert "markdown" in prompt


def test_tool_schema_lists_topics_and_prompt_rejects_irrelevant_hits(base_env):
    from voice_agent.knowledge import KnowledgeBase

    cfg = load_config(base_env)
    schema = knowledge_tool_schema(KnowledgeBase.from_file(cfg.knowledge_path))
    assert "- Câu hỏi?" in schema.properties["query"]["description"]
    assert "cả khi found=true" in build_system_prompt(cfg)


def test_gemini_rejects_openai_voice(base_env):
    env = {**base_env, "TTS_PROVIDER": "gemini", "GEMINI_API_KEY": "x", "TTS_VOICE": "marin"}
    with pytest.raises(ConfigError, match="TTS_VOICE"):
        load_config(env).validate()


@pytest.mark.parametrize(("status", "ok"), [(200, True), (400, False), (429, False)])
def test_gemini_ping(base_env, monkeypatch, status, ok):
    """Key đi trong header, không nằm trong URL (URL hay bị ghi vào log)."""
    seen = {}

    def fake_get(url, headers, timeout):
        seen.update(url=url, headers=headers)
        return httpx.Response(status)

    monkeypatch.setattr(httpx, "get", fake_get)
    cfg = load_config({**base_env, "GEMINI_API_KEY": "g-key"})
    assert ping_provider(cfg, "gemini")[0] is ok
    assert "g-key" not in seen["url"] and seen["headers"]["x-goog-api-key"] == "g-key"


@pytest.mark.parametrize(("env", "secs"), [({}, 3.0), ({"SMART_TURN_STOP_SECS": "1.5"}, 1.5)])
def test_smart_turn_wait_is_configurable(base_env, env, secs):
    cfg = load_config({**base_env, **env})
    cfg.validate()
    strategies = build_turn_strategies(cfg)
    assert strategies.start, "phải giữ strategy bắt đầu lượt mặc định"
    assert strategies.stop[0]._turn_analyzer.params.stop_secs == secs
