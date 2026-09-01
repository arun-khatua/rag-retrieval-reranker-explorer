from django.urls import path

from .views import RerankView, RetrievalView

urlpatterns = [path("retrieve/", RetrievalView.as_view()), path("rerank/", RerankView.as_view())]

