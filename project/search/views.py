from django.shortcuts import render

# Create your views here.
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Q
from products.models import Product
from stores.models import Inventory
from django.core.cache import cache
from products.models import Product



class ProductSearchAPIView(APIView):

    def get(self, request):

        q = request.GET.get('q')
        category = request.GET.get('category')
        min_price = request.GET.get('min_price')
        max_price = request.GET.get('max_price')
        store_id = request.GET.get('store_id')
        in_stock = request.GET.get('in_stock')
        sort = request.GET.get('sort', 'relevance')
        page = int(request.GET.get('page', 1))
        page_size = 10

        products = Product.objects.all()

        # 🔎 Keyword search
        if q:
            products = products.filter(
                Q(title__icontains=q) |
                Q(description__icontains=q) |
                Q(category__name__icontains=q)
            )

        # 📂 Category filter
        if category:
            products = products.filter(category__name__iexact=category)

        # 💰 Price filter
        if min_price:
            products = products.filter(price__gte=min_price)
        if max_price:
            products = products.filter(price__lte=max_price)

        # 📦 Store stock filter
        if store_id:
            products = products.filter(inventories__store_id=store_id)

            if in_stock == 'true':
                products = products.filter(inventories__quantity__gt=0)

        products = products.distinct()

        # 🔃 Sorting
        if sort == 'price':
            products = products.order_by('price')
        elif sort == 'newest':
            products = products.order_by('-created_at')

        # 📄 Pagination
        total = products.count()
        start = (page - 1) * page_size
        end = start + page_size

        products = products[start:end]

        results = []

        for product in products:

            item = {
                "id": product.id,
                "title": product.title,
                "price": product.price,
                "category": product.category.name
            }

            if store_id:
                inventory = Inventory.objects.filter(
                    store_id=store_id,
                    product=product
                ).first()
                item["quantity"] = inventory.quantity if inventory else 0

            results.append(item)

        return Response({
            "total": total,
            "page": page,
            "page_size": page_size,
            "results": results
        })





class AutocompleteAPIView(APIView):

    def get(self, request):

        q = request.GET.get('q', '').strip()

        if len(q) < 3:
            return Response({"results": []})

        cache_key = f"autocomplete:{q}"

        cached = cache.get(cache_key)
        if cached:
            return Response({"results": cached})

        # Prefix matches first
        prefix_matches = Product.objects.filter(
            title__istartswith=q
        ).values_list('title', flat=True)[:10]

        remaining_slots = 10 - len(prefix_matches)

        general_matches = []

        if remaining_slots > 0:
            general_matches = Product.objects.filter(
                title__icontains=q
            ).exclude(
                title__istartswith=q
            ).values_list('title', flat=True)[:remaining_slots]

        results = list(prefix_matches) + list(general_matches)

        # Cache for 5 minutes
        cache.set(cache_key, results, timeout=300)

        return Response({"results": results})
