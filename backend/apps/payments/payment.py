import requests
from django.core.exceptions import ValidationError

from apps.orders.models import Order
from apps.payments.models import Payment
from shop import settings


def request_payment(request, order_id):
    order = Order.objects.filter(pk=order_id, user=request.user.id).first()
    payload = {
        "merchant_id": settings.ZARINPAL_MERCHANT_ID,
        "amount": int(order.discounted_price * 10),
        "callback_url": settings.ZARINPAL_CALLBACK_URL,
        "description": f"Payment for {order.id}",
    }
    response = requests.post(settings.ZARINPAL_REQUEST, json=payload)
    result = response.json()
    data = result.get('data', {})
    if response.status_code == 200 and data.get("code") == 100:
        authority = data.get('authority')
        Payment.objects.create(
            order=order,
            amount=order.discounted_price,
            authority=authority,
            status=Payment.Status.PENDING,
        )
        return f"{settings.ZARINPAL_STARTPAY}{authority}"
    else:
        raise ValidationError("there is a problem with your request.")


def verify_payment(authority, amount):
    payload = {
        "merchant_id": settings.ZARINPAL_MERCHANT_ID,
        "amount": amount,
        "authority": authority,
    }
    response = requests.post(settings.ZARINPAL_VERIFY, json=payload)
    result = response.json()
    data = result.get('data', {})
    code = data.get("code")

    if code in (100, 101):
        return data

    raise ValidationError(
        result.get("errors") or "Payment verification failed."
    )
