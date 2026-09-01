from django.conf import settings
from rest_framework import serializers


class RetrievalRequestSerializer(serializers.Serializer):
    documents = serializers.ListField(
        child=serializers.CharField(trim_whitespace=True, allow_blank=False, max_length=settings.MAX_DOCUMENT_LENGTH),
        min_length=1,
        max_length=settings.MAX_DOCUMENTS,
    )
    query = serializers.CharField(trim_whitespace=True, allow_blank=False, max_length=settings.MAX_DOCUMENT_LENGTH)
    top_k = serializers.IntegerField(min_value=1, max_value=settings.MAX_DOCUMENTS)

    def validate(self, attrs):
        if attrs["top_k"] > len(attrs["documents"]):
            raise serializers.ValidationError({"top_k": "top_k cannot exceed the number of document chunks."})
        return attrs

