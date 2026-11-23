from django.urls import path

from apps.payments.views import PaymentAPIView, PaymentCallbackAPIView

urlpatterns = [
    path("payments/<int:order_id>/", PaymentAPIView.as_view()),
    path("payments/callback/", PaymentCallbackAPIView.as_view(), name= "payments-callback"),
]
