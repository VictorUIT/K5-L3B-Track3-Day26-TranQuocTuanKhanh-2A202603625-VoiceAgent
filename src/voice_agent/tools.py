"""Tool (function calling) mà LLM được phép gọi.

Logic tool viết thuần Python (``search_knowledge``) để test offline; phần adapter
cho Pipecat (``knowledge_tool_schema`` + ``make_knowledge_handler``) chỉ là lớp mỏng.
"""

from __future__ import annotations

from typing import Any

from loguru import logger

from .config import AgentConfig
from .knowledge import KnowledgeBase

SEARCH_KNOWLEDGE = "search_knowledge"


def search_knowledge(kb: KnowledgeBase, cfg: AgentConfig, query: str) -> dict[str, Any]:
    """Kết quả trả cho LLM. Luôn có ``found``; khi found=false không có dữ liệu để bịa."""
    query = (query or "").strip()
    if not query:
        return {"found": False, "reason": "empty_query", "results": []}
    hits = kb.search(query, top_k=cfg.kb_top_k, min_score=cfg.kb_min_score)
    return {
        "found": bool(hits),
        "query": query,
        "results": [h.as_dict() for h in hits],
    }


def knowledge_tool_schema(kb: KnowledgeBase | None = None):
    """Có ``kb`` thì liệt kê chủ đề, để LLM viết lại câu văn nói bằng từ trong tài liệu."""
    from pipecat.adapters.llm.schemas.function_schema import FunctionSchema

    query_help = "Câu hỏi của người dùng, viết lại ngắn gọn, đủ từ khoá."
    if kb is not None:
        topics = "\n".join(f"- {e.question}" for e in kb.entries)
        query_help += f" Ưu tiên dùng từ trong các chủ đề có sẵn:\n{topics}"

    return FunctionSchema(
        name=SEARCH_KNOWLEDGE,
        description=(
            "Tìm câu trả lời trong tài liệu nội bộ. Gọi tool này cho mọi câu hỏi kiến thức "
            "trước khi trả lời."
        ),
        properties={
            "query": {
                "type": "string",
                "description": query_help,
            }
        },
        required=["query"],
    )


def make_knowledge_handler(kb: KnowledgeBase, cfg: AgentConfig):
    async def handler(params) -> None:
        query = str(params.arguments.get("query", ""))
        result = search_knowledge(kb, cfg, query)
        logger.info(
            "tool={} query={!r} found={} top_score={}",
            SEARCH_KNOWLEDGE,
            query,
            result["found"],
            result["results"][0]["score"] if result["results"] else None,
        )
        await params.result_callback(result)

    return handler
