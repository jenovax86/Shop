import requests
from django.db import transaction
from django.utils import timezone
from rest_framework import status
from rest_framework.generics import get_object_or_404
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.orders.models import Order
from apps.payments.models import Payment
from apps.payments.serializers import PaymentSerializer
from apps.payments.payment import request_payment, verify_payment


class PaymentAPIView(APIView):
    serializer_class = PaymentSerializer

    def post(self, request, order_id):
        payment = request_payment(request, order_id)
        return Response({"url": payment}, status=status.HTTP_201_CREATED)


class PaymentCallbackAPIView(APIView):
    serializer_class = PaymentSerializer
    permission_classes = [AllowAny]

    def get(self, request):
        authority = request.query_params.get("Authority")
        gateway_status = request.query_params.get("Status", "").upper()

        if not authority:
            return Response(
                {"detail": "Authority is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if gateway_status not in ("OK", "NOK"):
            return Response(
                {"detail": "Invalid gateway status."},
                status=status.HTTP_400_BAD_REQUEST
            )

        payment = get_object_or_404(
            Payment,
            authority=authority
        )

        if payment.status in (
                Payment.Status.REFUNDED,
                Payment.Status.SUCCESS,
        ):
            return Response({
                "detail": "Payment already processed.",
                "ref_id": payment.ref_id,
                "payment_status": payment.status,
            })

        if payment.status != Payment.Status.PENDING:
            return Response({
                "detail": "Payment is not in progress.",
                "payment_status": payment.status,
            })

        if gateway_status == "NOK":
            with transaction.atomic():
                locked_payment = Payment.objects.select_for_update().get(
                    pk=payment.pk
                )

                if locked_payment.status == Payment.Status.PENDING:
                    locked_payment.status = Payment.Status.CANCELLED
                    locked_payment.updated_at = timezone.now()

                    locked_payment.save(
                        update_fields=["status", "updated_at"]
                    )

                current_status = locked_payment.status

            if current_status in (
                    Payment.Status.SUCCESS,
                    Payment.Status.REFUNDED,
            ):
                return Response({
                    "detail": "Payment already processed.",
                    "ref_id": locked_payment.ref_id,
                    "payment_status": current_status,
                })

            return Response({
                "detail": "Payment was cancelled.",
                "payment_status": current_status,
            }, status=status.HTTP_200_OK)

        gateway_amount = payment.amount * 10

        if gateway_amount != gateway_amount.to_integral_value():
            return Response(
                {"detail": "Invalid payment amount."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            verification = verify_payment(
                authority=authority,
                amount=int(gateway_amount)
            )

        except (requests.RequestException, ValueError):
            return Response(
                {"detail": "Could not verify payment with gateway."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

        data = verification.get("data")
        errors = verification.get("errors")

        code = data.get("code")

        if code is None:
            code = errors.get("code")

        try:
            code = int(code)
        except (TypeError, ValueError):
            return Response(
                {"detail": "Invalid verification response."},
                status=status.HTTP_502_BAD_GATEWAY
            )


        if code == -51:
            with transaction.atomic():
                locked_payment = Payment.objects.select_for_update().get(
                    pk=payment.pk
                )

                if locked_payment.status == Payment.Status.PENDING:
                    locked_payment.status = Payment.Status.FAILED
                    locked_payment.updated_at = timezone.now()

                    locked_payment.save(
                        update_fields=["status", "updated_at"]
                    )

                current_status = locked_payment.status

            if current_status in (
                    Payment.Status.SUCCESS,
                    Payment.Status.REFUNDED,
            ):
                return Response({
                    "detail": "Payment already processed.",
                    "ref_id": locked_payment.ref_id,
                    "payment_status": current_status,
                })

            return Response({
                "detail": "Payment was not completed.",
                "payment_status": current_status,
                "gateway_code": code,
            })


        if code not in (100, 101):
            return Response(
                {
                    "detail": "Payment verification failed.",
                    "gateway_code": code,
                },
                status=status.HTTP_502_BAD_GATEWAY
            )

        ref_id = data.get("ref_id")

        if ref_id is None:
            return Response(
                {"detail": "Gateway did not return ref_id."},
                status=status.HTTP_502_BAD_GATEWAY
            )

        with transaction.atomic():

            locked_payment = Payment.objects.select_for_update().get(
                pk=payment.pk
            )

            if locked_payment.status in (
                    Payment.Status.SUCCESS,
                    Payment.Status.REFUNDED,
            ):
                return Response({
                    "detail": "Payment already processed.",
                    "ref_id": locked_payment.ref_id,
                    "payment_status": locked_payment.status,
                })

            if locked_payment.status != Payment.Status.PENDING:
                return Response({
                    "detail": "Payment is no longer in progress.",
                    "payment_status": locked_payment.status,
                })

            order = Order.objects.select_for_update().get(
                pk=locked_payment.order_id
            )

            locked_payment.status = Payment.Status.SUCCESS
            locked_payment.ref_id = ref_id
            locked_payment.updated_at = timezone.now()

            locked_payment.save(
                update_fields=[
                    "status",
                    "ref_id",
                    "updated_at",
                ]
            )

            if order.state == Order.State.PENDING:
                order.state = Order.State.ACTIVE
                order.updated_at = timezone.now()

                order.save(
                    update_fields=["state", "updated_at"]
                )

            order_state = order.state

        return Response({
            "detail": "Payment verified successfully.",
            "ref_id": ref_id,
            "payment_status": Payment.Status.SUCCESS,
            "order_status": order_state,
        }, status=status.HTTP_200_OK)
