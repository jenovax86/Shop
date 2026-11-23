from rest_framework.routers import DefaultRouter

from apps.coupons.views import CouponsViewSet

router = DefaultRouter()
router.register("coupons", CouponsViewSet)

urlpatterns = router.urls
