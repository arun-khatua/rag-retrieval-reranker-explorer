import json
import os
from unittest.mock import patch

import numpy as np
from django.conf import settings
from django.test import SimpleTestCase

from retrieval.services import RERANK_UNAVAILABLE_MESSAGE, ProviderError, rerank, retrieve


class FakeEmbeddingModel:
    def encode(self, texts, normalize_embeddings=True):
        return np.array([[1, 0], [1, 0], [0, 1], [0.8, 0.2]], dtype=float)


class FakeGroqClient:
    @staticmethod
    def invoke(prompt):
        content = json.dumps({"rankings": [{"id": 0, "score": 30}, {"id": 2, "score": 90}]})
        return type("Completion", (), {"content": content})()


class RetrievalServiceTests(SimpleTestCase):
    def test_retrieve_orders_by_cosine_similarity(self):
        response = retrieve(["same", "different", "close"], "query", 2, model=FakeEmbeddingModel())
        self.assertEqual([item["id"] for item in response["results"]], [0, 2])
        self.assertEqual(response["results"][0]["cosine_similarity"], 1.0)
        self.assertEqual(len(response["query_position"]), 2)

    def test_rerank_validates_and_reorders_results(self):
        results = [
            {"id": 0, "document": "first", "cosine_rank": 1, "cosine_similarity": 0.9},
            {"id": 2, "document": "second", "cosine_rank": 2, "cosine_similarity": 0.8},
        ]
        ranked = rerank("query", results, llm=FakeGroqClient())
        self.assertEqual([item["id"] for item in ranked], [2, 0])
        self.assertEqual(ranked[0]["rank_change"], 1)

    def test_rerank_requires_complete_scores(self):
        class InvalidClient(FakeGroqClient):
            @staticmethod
            def invoke(prompt):
                content = json.dumps({"rankings": [{"id": 0, "score": 10}]})
                return type("Completion", (), {"content": content})()

        with self.assertRaises(ProviderError):
            rerank(
                "query",
                [
                    {"id": 0, "document": "first", "cosine_rank": 1},
                    {"id": 1, "document": "second", "cosine_rank": 2},
                ],
                llm=InvalidClient(),
            )

    @patch.dict(os.environ, {"GROQ_API_KEY": "test-key"}, clear=True)
    @patch("langchain_groq.ChatGroq")
    def test_rerank_uses_configured_groq_model(self, mock_chat_groq):
        mock_chat_groq.return_value.invoke.return_value.content = json.dumps(
            {"rankings": [{"id": 0, "score": 90}]}
        )

        rerank("query", [{"id": 0, "document": "first", "cosine_rank": 1}])

        mock_chat_groq.assert_called_once_with(
            model=settings.GROQ_RERANK_MODEL,
            api_key="test-key",
            temperature=0,
            model_kwargs={"response_format": {"type": "json_object"}},
        )

    def test_rerank_hides_provider_error_details(self):
        class FailingClient:
            @staticmethod
            def invoke(prompt):
                raise RuntimeError("model_not_found: unavailable-model")

        with self.assertRaisesRegex(ProviderError, RERANK_UNAVAILABLE_MESSAGE) as raised:
            rerank("query", [{"id": 0, "document": "first", "cosine_rank": 1}], llm=FailingClient())

        self.assertNotIn("unavailable-model", str(raised.exception))
