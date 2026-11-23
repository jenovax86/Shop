from django.urls import path, include
from core.docs import OpenAPISchemaView, SwaggerUIView

urlpatterns = [
    path("api/schema/", OpenAPISchemaView.as_view(), name="openapi-schema"),
    path("api/docs/", SwaggerUIView.as_view(url_name="openapi-schema"), name="swagger-ui"),
    path("api/v1/auth/", include("apps.sessions.urls")),
    path("api/v1/auth/", include("apps.auth.urls")),
    path("api/v1/", include('apps.users.urls')),
    path("api/v1/", include("apps.addresses.urls")),
    path("api/v1/", include('apps.categories.urls')),
    path("api/v1/", include('apps.products.urls')),
    path("api/v1/", include("apps.orders.urls")),
    path("api/v1/", include("apps.carts.urls")),
    path("api/v1/", include("apps.coupons.urls")),
    path("api/v1/", include("apps.payments.urls")),

]
