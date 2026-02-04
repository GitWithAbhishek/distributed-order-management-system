from django.shortcuts import render
from django.db import transaction
from django.db.models import Count

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import Order, OrderItem
from .serializers import OrderCreateSerializer

from stores.models import Store, Inventory
from products.models import Product

from .tasks import send_order_confirmation

class OrderCreateAPIView(APIView):

    def post(self, request):
        serializer = OrderCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        store_id = serializer.validated_data['store_id']
        items = serializer.validated_data['items']

        try:
            store = Store.objects.get(id=store_id)
        except Store.DoesNotExist:
            return Response({"error": "Store not found"}, status=404)

        with transaction.atomic():

            order = Order.objects.create(store=store, status='PENDING')

            insufficient = False
            inventory_map = {}

            for item in items:
                product_id = item['product_id']
                qty = item['quantity_requested']

                try:
                    inventory = Inventory.objects.select_for_update().get(
                        store=store,
                        product_id=product_id
                    )
                except Inventory.DoesNotExist:
                    insufficient = True
                    break

                if inventory.quantity < qty:
                    insufficient = True
                    break

                inventory_map[inventory] = qty

            # Create order items
            for item in items:
                OrderItem.objects.create(
                    order=order,
                    product_id=item['product_id'],
                    quantity_requested=item['quantity_requested']
                )

            if insufficient:
                order.status = 'REJECTED'
                order.save()
                return Response({
                    "order_id": order.id,
                    "status": "REJECTED",
                    "message": "Insufficient stock"
                })

            # Deduct stock
            for inventory, qty in inventory_map.items():
                inventory.quantity -= qty
                inventory.save()

            order.status = 'CONFIRMED'
            order.save()
            send_order_confirmation.delay(order.id)

        return Response({
            "order_id": order.id,
            "status": "CONFIRMED"
        }, status=status.HTTP_201_CREATED)



class StoreOrdersAPIView(APIView):

    def get(self, request, store_id):

        orders = (
            Order.objects
            .filter(store_id=store_id)
            .annotate(total_items=Count('items'))
            .order_by('-created_at')
        )

        data = []

        for order in orders:
            data.append({
                "order_id": order.id,
                "status": order.status,
                "created_at": order.created_at,
                "total_items": order.total_items
            })

        return Response(data)