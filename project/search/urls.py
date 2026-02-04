from django.urls import path
from .views import ProductSearchAPIView, AutocompleteAPIView

urlpatterns = [
    path('api/search/products/', ProductSearchAPIView.as_view()),
    path('api/search/suggest/', AutocompleteAPIView.as_view()),
]
