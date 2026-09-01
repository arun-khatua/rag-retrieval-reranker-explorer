import logging

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import RetrievalRequestSerializer
from .services import ProviderError, rerank, retrieve

logger = logging.getLogger(__name__)


class RetrievalView(APIView):
    def post(self, request):
        serializer = RetrievalRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            return Response(retrieve(**data))
        except ProviderError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_503_SERVICE_UNAVAILABLE)


class RerankView(APIView):
    def post(self, request):
        serializer = RetrievalRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            retrieval = retrieve(**data)
            retrieval["results"] = rerank(data["query"], retrieval["results"])
            return Response(retrieval)
        except ProviderError as exc:
            logger.warning("Reranking request failed.", exc_info=True)
            return Response({"detail": str(exc)}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
