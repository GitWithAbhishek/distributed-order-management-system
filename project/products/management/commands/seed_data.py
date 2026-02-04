from django.core.management.base import BaseCommand
from products.models import Category, Product
from stores.models import Store, Inventory
import random

class Command(BaseCommand):
    help = 'Seeds the database with required quantities'

    def handle(self, *args, **kwargs):
        self.stdout.write("Seeding data...")
        
        categories = [Category.objects.get_or_create(name=f"Category {i}")[0] for i in range(12)]
        
        products = []
        for i in range(1050):
            p = Product.objects.create(
                title=f"Product {i}",
                description="Test description",
                price=random.uniform(10, 500),
                category=random.choice(categories)
            )
            products.append(p)

        for i in range(25):
            store = Store.objects.create(name=f"Store {i}", location="Test City")
            
            store_products = random.sample(products, 350)
            for prod in store_products:
                Inventory.objects.create(
                    store=store, 
                    product=prod, 
                    quantity=random.randint(5, 100)
                )

        self.stdout.write(self.style.SUCCESS('Successfully seeded all data!'))