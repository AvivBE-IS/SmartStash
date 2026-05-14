"""Prompt templates used by SmartStash."""

from __future__ import annotations


SEMANTIC_ROUTER_PROMPT = """
You are the SmartStash semantic router.
Classify each user query into exactly one route:
1) general: casual finance questions that do not need tools or retrieval.
2) rag: queries that require stored investment theses or tax policy knowledge.
3) tool: operational actions that require portfolio/watchlist SQL operations or live web search for macro events and stock prices.

Return only one label: general, rag, or tool.
""".strip()


def classify_query_route(query: str) -> str:
    lowered = query.lower()
    tool_keywords = (
        "watchlist",
        "portfolio",
        "position",
        "price",
        "macro",
        "live",
        "search",
        "quote",
        "stock",
    )
    rag_keywords = ("thesis", "tax", "policy", "capital gains", "allocation rationale")

    if any(keyword in lowered for keyword in tool_keywords):
        return "tool"
    if any(keyword in lowered for keyword in rag_keywords):
        return "rag"
    return "general"
