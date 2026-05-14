"""Mock ChromaDB-like service for SmartStash retrieval."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class MockChromaCollection:
    name: str
    _docs: dict[str, dict[str, Any]] = field(default_factory=dict)

    def add(
        self,
        *,
        documents: list[str],
        metadatas: list[dict[str, Any]] | None = None,
        ids: list[str],
    ) -> None:
        metadatas = metadatas or [{} for _ in documents]
        for doc_id, document, metadata in zip(ids, documents, metadatas, strict=True):
            self._docs[doc_id] = {"document": document, "metadata": metadata}

    def query(self, *, query_texts: list[str], n_results: int = 3) -> dict[str, list[list[Any]]]:
        results_documents: list[list[str]] = []
        results_metadatas: list[list[dict[str, Any]]] = []
        for query_text in query_texts:
            normalized_terms = set(query_text.lower().split())
            ranked = sorted(
                self._docs.values(),
                key=lambda item: len(normalized_terms.intersection(set(item["document"].lower().split()))),
                reverse=True,
            )
            top = ranked[:n_results]
            results_documents.append([item["document"] for item in top])
            results_metadatas.append([item["metadata"] for item in top])
        return {"documents": results_documents, "metadatas": results_metadatas}


@dataclass
class MockChromaClient:
    _collections: dict[str, MockChromaCollection] = field(default_factory=dict)

    def get_or_create_collection(self, name: str) -> MockChromaCollection:
        if name not in self._collections:
            self._collections[name] = MockChromaCollection(name=name)
        return self._collections[name]


class InvestmentKnowledgeDB:
    def __init__(self) -> None:
        self.client = MockChromaClient()
        self.theses_collection = self.client.get_or_create_collection("investment_theses")
        self.tax_collection = self.client.get_or_create_collection("tax_policies")

    def add_investment_thesis(self, thesis_id: str, content: str, metadata: dict[str, Any]) -> None:
        self.theses_collection.add(documents=[content], metadatas=[metadata], ids=[thesis_id])

    def add_tax_policy(self, policy_id: str, content: str, metadata: dict[str, Any]) -> None:
        self.tax_collection.add(documents=[content], metadatas=[metadata], ids=[policy_id])

    def query_investment_theses(self, query: str, n_results: int = 3) -> dict[str, list[list[Any]]]:
        return self.theses_collection.query(query_texts=[query], n_results=n_results)

    def query_tax_policies(self, query: str, n_results: int = 3) -> dict[str, list[list[Any]]]:
        return self.tax_collection.query(query_texts=[query], n_results=n_results)


def setup_mock_chromadb() -> InvestmentKnowledgeDB:
    return InvestmentKnowledgeDB()
