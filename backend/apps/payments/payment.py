import requests
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404

from apps.orders.models import Order
from apps.payments.models import Payment
from shop import settings


def request_payment(request, order_id):
    order = get_object_or_404(
        Order,
        pk=order_id,
        user=request.user
    )

    payload = {
        "merchant_id": settings.ZARINPAL_MERCHANT_ID,
        "amount": int(order.discounted_price * 10),
        "callback_url": settings.ZARINPAL_CALLBACK_URL,
        "description": f"Payment for {order.id}",
    }

    try:
        response = requests.post(settings.ZARINPAL_REQUEST, json=payload, timeout=20)
        result = response.json()
    except (requests.RequestException, ValueError):
        raise ValidationError(
            "Could not connect to payment gateway."
        )
    data = result.get("data")
    authority = data.get("authority")
    if data.get("code") != 100:
        raise ValidationError(
            result.get("errors") or "Payment request failed."
        )
    if not authority:
        raise ValidationError("Gateway did not return authority.")

    Payment.objects.create(
        order=order,
        amount=order.discounted_price,
        authority=authority,
        status=Payment.Status.PENDING,
    )
    return f"{settings.ZARINPAL_STARTPAY}{authority}"


def verify_payment(authority, amount):
    payload = {
        "merchant_id": settings.ZARINPAL_MERCHANT_ID,
        "amount": amount,
        "authority": authority,
    }
    response = requests.post(settings.ZARINPAL_VERIFY, json=payload, timeout=20)
    response.raise_for_status()
    result = response.json()

    if not isinstance(result, dict):
        raise ValueError("Invalid gateway response.")

    return result
