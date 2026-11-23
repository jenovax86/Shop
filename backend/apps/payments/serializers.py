from rest_framework import serializers

from apps.payments.models import Payment


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ["id", "order", "amount", "authority", "ref_id", "status", "url"]
        read_only_fields = fields

    url = serializers.HyperlinkedIdentityField(view_name="payment-detail")
