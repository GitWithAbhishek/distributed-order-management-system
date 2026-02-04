from django.urls import path
from .views import OrderCreateAPIView, StoreOrdersAPIView

urlpatterns = [
    path('orders/', OrderCreateAPIView.as_view()),
    path('stores/<int:store_id>/orders/', StoreOrdersAPIView.as_view()),
]
