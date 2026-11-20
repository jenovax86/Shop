from django.db import models
from django.db.models.functions import Now

from orders.models import Order


class Payment(models.Model):
    class Meta:
        db_table = 'payment'

    class Status(models.TextChoices):
        PENDING = "pending", "Pending",
        SUCCESS = "success", "Success",
        FAILED = "failed", "Failed",
        CANCELLED = "cancelled", "Cancelled",
        REFUNDED = "refunded", "Refunded"

    order = models.ForeignKey(Order, on_delete=models.PROTECT)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    authority = models.CharField(max_length=36, unique=True, null=True, blank=True)
    ref_id = models.BigIntegerField(null=True, blank=True)
    gateway_amount = models.PositiveBigIntegerField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(db_default=Now())
    updated_at = models.DateTimeField(db_default=Now())
