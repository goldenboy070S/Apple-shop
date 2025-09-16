
from django.contrib import admin
from django.urls import path,include
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView, TokenVerifyView
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from django.conf import settings
from django.conf.urls.static import static
from rest_framework import permissions


schema_view = get_schema_view(
    openapi.Info(
        title="Online Shop API",
        default_version='v1',
        description="API documentation for the Alehson platform.",
        contact=openapi.Contact(email="shop22@gmail.com"),
        license=openapi.License(name="BSD License"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)


urlpatterns = [
    path('admin/', admin.site.urls),
    path("api-auth/", include("rest_framework.urls")),
    path('api/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path("", schema_view.with_ui("swagger", cache_timeout=0), name="schema-swagger-ui"),
    path("redoc/", schema_view.with_ui("redoc", cache_timeout=0), name="schema-redoc"),
    path('', include('shop.urls'))

    
    # UserProfile
    # path("users/", UserProfileViewSet.as_view({'get': 'list', 'post': 'create'})),
    # path("users/<int:pk>/", UserProfileViewSet.as_view({'get': 'retrieve', 'put': 'update', 'delete': 'destroy'})),

    # # Category
    # path("categories/", CategoryViewSet.as_view({'get': 'list', 'post': 'create'})),
    # path("categories/<int:pk>/", CategoryViewSet.as_view({'get': 'retrieve', 'put': 'update', 'delete': 'destroy'})),

    # # Product
    # path("products/", ProductViewSet.as_view({'get': 'list', 'post': 'create'})),
    # path("products/<int:pk>/", ProductViewSet.as_view({'get': 'retrieve', 'put': 'update', 'delete': 'destroy'})),

    # # ProductImage
    # path("product-images/", ProductImageViewSet.as_view({'get': 'list', 'post': 'create'})),
    # path("product-images/<int:pk>/", ProductImageViewSet.as_view({'get': 'retrieve', 'put': 'update', 'delete': 'destroy'})),

    # # Review
    # path("reviews/", ReviewViewSet.as_view({'get': 'list', 'post': 'create'})),
    # path("reviews/<int:pk>/", ReviewViewSet.as_view({'get': 'retrieve', 'put': 'update', 'delete': 'destroy'})),

    # # Cart
    # path("carts/", CartViewSet.as_view({'get': 'list', 'post': 'create'})),
    # path("carts/<int:pk>/", CartViewSet.as_view({'get': 'retrieve', 'put': 'update', 'delete': 'destroy'})),

    # # CartItem
    # path("cart-items/", CartItemViewSet.as_view({'get': 'list', 'post': 'create'})),
    # path("cart-items/<int:pk>/", CartItemViewSet.as_view({'get': 'retrieve', 'put': 'update', 'delete': 'destroy'})),

    # # Order
    # path("orders/", OrderViewSet.as_view({'get': 'list', 'post': 'create'})),
    # path("orders/<int:pk>/", OrderViewSet.as_view({'get': 'retrieve', 'put': 'update', 'delete': 'destroy'})),

    # # OrderItem
    # path("order-items/", OrderItemViewSet.as_view({'get': 'list', 'post': 'create'})),
    # path("order-items/<int:pk>/", OrderItemViewSet.as_view({'get': 'retrieve', 'put': 'update', 'delete': 'destroy'})),

    # # ContactMessage
    # path("contact-messages/", ContactMessageViewSet.as_view({'get': 'list', 'post': 'create'})),
    # path("contact-messages/<int:pk>/", ContactMessageViewSet.as_view({'get': 'retrieve', 'put': 'update', 'delete': 'destroy'})),

    # # NewsletterSubscriber
    # path("newsletter-subscribers/", NewsletterSubscriberViewSet.as_view({'get': 'list', 'post': 'create'})),
    # path("newsletter-subscribers/<int:pk>/", NewsletterSubscriberViewSet.as_view({'get': 'retrieve', 'put': 'update', 'delete': 'destroy'})),
]

# Static va media fayllar
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
