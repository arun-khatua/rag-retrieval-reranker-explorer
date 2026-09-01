from unittest.mock import patch

from rest_framework.test import APITestCase

from retrieval.services import RERANK_UNAVAILABLE_MESSAGE, ProviderError


class RetrievalApiTests(APITestCase):
    @patch("retrieval.views.retrieve")
    def test_retrieve_endpoint_returns_results(self, mock_retrieve):
        mock_retrieve.return_value = {"query_position": [0, 0], "results": [], "total_documents": 1}
        response = self.client.post(
            "/api/retrieve/", {"documents": ["A document"], "query": "query", "top_k": 1}, format="json"
        )
        self.assertEqual(response.status_code, 200)

    def test_rejects_top_k_larger_than_documents(self):
        response = self.client.post(
            "/api/retrieve/", {"documents": ["A document"], "query": "query", "top_k": 2}, format="json"
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("top_k", response.data)

    @patch("retrieval.views.logger")
    @patch("retrieval.views.rerank", side_effect=ProviderError(RERANK_UNAVAILABLE_MESSAGE))
    @patch("retrieval.views.retrieve")
    def test_rerank_endpoint_returns_safe_provider_error(self, mock_retrieve, mock_rerank, mock_logger):
        mock_retrieve.return_value = {"query_position": [0, 0], "results": [], "total_documents": 1}

        response = self.client.post(
            "/api/rerank/", {"documents": ["A document"], "query": "query", "top_k": 1}, format="json"
        )

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.data, {"detail": RERANK_UNAVAILABLE_MESSAGE})
        mock_rerank.assert_called_once_with("query", [])
        mock_logger.warning.assert_called_once_with("Reranking request failed.", exc_info=True)
