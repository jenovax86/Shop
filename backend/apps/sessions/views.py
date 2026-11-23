from django.utils import timezone
from rest_framework import viewsets, mixins, status
from rest_framework.exceptions import AuthenticationFailed

from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.users.permissions import is_admin
from apps.sessions.models import Session
from apps.sessions.serializers import SessionSerializer, RevokeSessionSerializer


class SessionViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    serializer_class = SessionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Session.objects.all().order_by("-created_at")
        if getattr(self, "swagger_fake_view", False):
            return queryset.none()
        if is_admin(self.request.user):
            return queryset
        return queryset.filter(user=self.request.user, revoked_at__isnull=True, expires_at__gt=timezone.now())

    def get_serializer_class(self):
        if self.action == 'revoke':
            return RevokeSessionSerializer
        return SessionSerializer

    @action(detail=False, methods=['post'])
    def revoke(self, request):
        serializer = RevokeSessionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        revoked_sessions = self.get_queryset().filter(pk__in=serializer.validated_data['session_ids'],
                                                      revoked_at__isnull=True).update(revoked_at=timezone.now())
        return Response({'meta': {'revoked_sessions': revoked_sessions}})

    @action(detail=False, methods=['post'])
    def logout(self, request):
        payload = request.auth

        if payload is None or not payload.get('sid'):
            raise AuthenticationFailed("invalid session token.")

        self.get_queryset().filter(pk=payload['sid'], user=request.user, revoked_at__isnull=True).update(
            revoked_at=timezone.now())
        response = Response(status=status.HTTP_204_NO_CONTENT)
        response.delete_cookie('refresh')

        return response
