from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from apps.coupons.models import Coupon
from apps.coupons.serializers import CouponSerializer
from apps.users.mixins import OwnerQuerysetMixin
from apps.users.permissions import IsAdminOrReadOnly


class CouponsViewSet(OwnerQuerysetMixin, viewsets.ModelViewSet):
    queryset = Coupon.objects.all()
    serializer_class = CouponSerializer
    permission_classes = [IsAuthenticated, IsAdminOrReadOnly]
