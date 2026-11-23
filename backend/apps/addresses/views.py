from rest_framework import viewsets

from apps.addresses.models import Address
from apps.addresses.serializers import AddressSerializer
from core.pagination import JSONAPIPagination
from apps.users.mixins import OwnerQuerysetMixin
from apps.users.permissions import IsAdminOrOwner


class AddressPagination(JSONAPIPagination):
    page_size = 10
    ordering = '-id'


class AddressViewSet(OwnerQuerysetMixin, viewsets.ModelViewSet):
    queryset = Address.objects.all()
    serializer_class = AddressSerializer
    pagination_class = AddressPagination
    permission_classes = [IsAdminOrOwner]
