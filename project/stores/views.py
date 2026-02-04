from django.shortcuts import render

# Create your views here.
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Inventory


class StoreInventoryAPIView(APIView):

    def get(self, request, store_id):

        inventories = (
            Inventory.objects
            .filter(store_id=store_id)
            .select_related('product__category')
            .order_by('product__title')
        )

        data = []

        for inv in inventories:
            data.append({
                "product": inv.product.title,
                "price": inv.product.price,
                "category": inv.product.category.name,
                "quantity": inv.quantity
            })

        return Response(data)
