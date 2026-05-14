import unittest

from nodes import smartstash_assistant
from prompts.templates import classify_query_route
from services.db_service import setup_mock_chromadb
from tools.custom_tools import (
    add_to_watchlist,
    get_portfolio_positions,
    get_watchlist,
    mock_live_market_search,
    upsert_portfolio_position,
)


class SmartStashTests(unittest.TestCase):
    def test_semantic_router_labels(self) -> None:
        self.assertEqual(classify_query_route("Show my portfolio"), "tool")
        self.assertEqual(classify_query_route("Explain my tax policy"), "rag")
        self.assertEqual(classify_query_route("What is diversification?"), "general")

    def test_watchlist_and_portfolio_tools(self) -> None:
        add_to_watchlist("AAPL", "Core holding candidate")
        upsert_portfolio_position("MSFT", 10, 300.5)
        self.assertTrue(any(item["symbol"] == "AAPL" for item in get_watchlist()))
        self.assertTrue(any(item["symbol"] == "MSFT" for item in get_portfolio_positions()))

    def test_mock_live_market_search(self) -> None:
        result = mock_live_market_search("live macro events and AAPL price")
        self.assertEqual(result["snapshot_date"], "2026-05-14")
        self.assertIn("AAPL", result["stock_prices"])
        self.assertGreater(len(result["macro_events"]), 0)

    def test_nodes_flow_with_guard_and_quality(self) -> None:
        blocked = smartstash_assistant("   ")
        self.assertEqual(blocked["route"], "blocked")

        tool_response = smartstash_assistant("show my watchlist")
        self.assertEqual(tool_response["route"], "tool")
        self.assertTrue(tool_response["quality_passed"])

        add_response = smartstash_assistant("add AAPL to watchlist")
        self.assertIn("AAPL saved to watchlist", add_response["response"])

    def test_rag_flow_uses_mock_chromadb(self) -> None:
        db = setup_mock_chromadb()
        db.add_investment_thesis("thesis-1", "Long-term AI infrastructure growth thesis.", {"sector": "tech"})
        db.add_tax_policy("tax-1", "Capital gains tax treatment varies by jurisdiction.", {"region": "US"})

        response = smartstash_assistant("summarize thesis and tax policy", knowledge_db=db)
        self.assertEqual(response["route"], "rag")
        self.assertIn("AI infrastructure", response["response"])
        self.assertIn("Capital gains", response["response"])


if __name__ == "__main__":
    unittest.main()
