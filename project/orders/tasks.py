from celery import shared_task
import time


@shared_task
def send_order_confirmation(order_id):
    time.sleep(2)  # simulate processing
    print(f"✅ Order {order_id} confirmed and processed asynchronously")
