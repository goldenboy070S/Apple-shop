from django.urls import path
from rest_framework.routers import DefaultRouter
from shop.views import (
    UserProfileViewSet,
    CategoryViewSet,
    ProductViewSet,
    ProductImageViewSet,
    ReviewViewSet,
    CartViewSet,
    CartItemViewSet,
    OrderViewSet,
    OrderItemViewSet,
    ContactMessageViewSet,
    NewsletterSubscriberViewSet
)

router = DefaultRouter()

router.register(r"users", UserProfileViewSet, basename='users')
router.register("categories", CategoryViewSet)
router.register("products", ProductViewSet)
router.register("product-images", ProductImageViewSet)
router.register("reviews", ReviewViewSet)
router.register("carts", CartViewSet)
router.register("cart-items", CartItemViewSet)
router.register("orders", OrderViewSet)
router.register("order-items", OrderItemViewSet)
router.register("contact-messages", ContactMessageViewSet)
router.register("newsletter-subscribers", NewsletterSubscriberViewSet)

urlpatterns = [] + router.urls