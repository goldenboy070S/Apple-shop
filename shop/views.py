from django.shortcuts import render
from rest_framework import viewsets, permissions, filters
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import BasePermission
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .utils import generate_auth_code
from .models import (
    User, Category, Product, ProductImage, Review,
    Cart, CartItem, Order, OrderItem, ContactMessage, NewsletterSubscriber
)
from .serializers import (
    ResetPasswordSerializer, SendResetCodeSerializer, UserProfileSerializer, CategorySerializer, ProductSerializer,
    ProductImageSerializer, ReviewSerializer, CartSerializer, CartItemSerializer,
    OrderSerializer, OrderItemSerializer, ContactMessageSerializer, NewsletterSubscriberSerializer, SendVerificationCodeSerializer, VerifyCodeSerializer, ChangePhoneRequestSerializer, ConfirmPhoneChangeSerializer
)

class IsAuthenticatedOrPostOnly(BasePermission):
    def has_permission(self, request, view):
        if request.method == 'POST' and not request.user.is_authenticated or request.user.is_superuser:
            return True
        elif request.method == 'GET' and request.user.is_superuser:
            return True
        return False    


# Custom pagination
class DefaultPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100

# USER PROFILE
class UserProfileViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    permission_classes = [IsAuthenticatedOrPostOnly]
    pagination_class = DefaultPagination

    def get_serializer_class(self):
        if self.action == 'send_verification_code':
            return SendVerificationCodeSerializer
        elif self.action == 'verify_code':
            return VerifyCodeSerializer
        elif self.action == 'send_reset_code':
            return SendResetCodeSerializer
        elif self.action == 'reset_password':
            return ResetPasswordSerializer
        elif self.action == 'change_phone_request':
            return ChangePhoneRequestSerializer
        elif self.action == 'confirm_phone_change':
            return ConfirmPhoneChangeSerializer
        return UserProfileSerializer

    @action(detail=False, methods=['post'], permission_classes=[])
    def send_verification_code(self, request):
        serializer = SendVerificationCodeSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        phone_number = serializer.validated_data["phone_number"]
        try:
            user = User.objects.get(phone_number=phone_number, is_active=False)
        except User.DoesNotExist:
            return Response(
                {"error": "Foydalanuvchi topilmadi yoki allaqachon tasdiqlangan!"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Auth code yangilash
        user.auth_code = generate_auth_code()  # Utilsdan import qilingan funksiya
        user.save()

        print(f"TEST MODE: {phone_number} uchun tasdiqlash kodi: {user.auth_code}")

        return Response({
            "message": "Tasdiqlash kodi yuborildi!",
            "test_auth_code": user.auth_code  # faqat test rejimi uchun
        }, status=status.HTTP_200_OK)

    @action(detail=False, methods=['post'], permission_classes=[])
    def verify_code(self, request):
        serializer = VerifyCodeSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        phone_number = serializer.validated_data["phone_number"]
        auth_code = serializer.validated_data["auth_code"]
        try:
            user = User.objects.get(phone_number=phone_number, auth_code=auth_code, is_active=False)
        except User.DoesNotExist:
            return Response(
                {"error": "Tasdiqlash kodi noto‘g‘ri yoki allaqachon faollashtirilgan!"},
                status=status.HTTP_400_BAD_REQUEST
            )

        user.is_active = True
        user.auth_code = None
        user.save()

        return Response({"message": "Foydalanuvchi muvaffaqiyatli faollashtirildi!"}, status=status.HTTP_200_OK)
    

    @action(detail=False, methods=['post'], permission_classes=[])
    def send_reset_code(self, request):
        serializer = SendResetCodeSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        phone_number = serializer.validated_data["phone_number"]
        try:
            user = User.objects.get(phone_number=phone_number)
        except User.DoesNotExist:
            return Response({"error": "Bu raqam bilan foydalanuvchi topilmadi!"}, status=404)

        user.auth_code = generate_auth_code()
        user.save()

        print(f"[TEST MODE] Parol tiklash kodi: {user.auth_code}")
        return Response({"message": "Parolni tiklash uchun kod yuborildi!"}, status=200)

    @action(detail=False, methods=['post'], permission_classes=[])
    def reset_password(self, request):
        serializer = ResetPasswordSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        try:
            user = User.objects.get(
                phone_number=data['phone_number'],
                auth_code=data['auth_code']
            )
        except User.DoesNotExist:
            return Response({"error": "Kod noto‘g‘ri yoki foydalanuvchi topilmadi!"}, status=400)

        user.set_password(data['new_password'])
        user.auth_code = None
        user.save()
        return Response({"message": "Parol muvaffaqiyatli o‘zgartirildi!"})
    
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def change_phone_request(self, request):
        serializer = ChangePhoneRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        new_phone = serializer.validated_data['new_phone_number']
        user = request.user
        user.auth_code = generate_auth_code()
        user.temp_phone_number = new_phone  
        user.save()

        print(f"TEST MODE: {new_phone} raqamga yuborilgan kod: {user.auth_code}")
        print(f"User: {request.user}, Auth: {request.auth}")
        
        return Response({
            "message": "Yangi telefon raqamga tasdiqlash kodi yuborildi.",
            "test_auth_code": user.auth_code  
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def confirm_phone_change(self, request):
        serializer = ConfirmPhoneChangeSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)

        user = request.user
        user.phone_number = user.temp_phone_number
        user.temp_phone_number = None
        user.auth_code = None
        user.save()

        return Response({
            "message": "Telefon raqam muvaffaqiyatli o‘zgartirildi."
        }, status=status.HTTP_200_OK)

# CATEGORY
class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]

# PRODUCT
class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all().order_by('-created_at')
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = DefaultPagination
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['price', 'created_at']

# PRODUCT IMAGE
class ProductImageViewSet(viewsets.ModelViewSet):
    queryset = ProductImage.objects.all()
    serializer_class = ProductImageSerializer
    permission_classes = [permissions.IsAdminUser]

# REVIEW
class ReviewViewSet(viewsets.ModelViewSet):
    queryset = Review.objects.all().order_by('-created_at')
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    pagination_class = DefaultPagination
    filter_backends = [filters.SearchFilter]
    search_fields = ['user__username', 'product__name', 'comment']

# CART
class CartViewSet(viewsets.ModelViewSet):
    queryset = Cart.objects.all()
    serializer_class = CartSerializer
    permission_classes = [permissions.IsAuthenticated]

# CART ITEM
class CartItemViewSet(viewsets.ModelViewSet):
    queryset = CartItem.objects.all()
    serializer_class = CartItemSerializer
    permission_classes = [permissions.IsAuthenticated]

# ORDER
class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all().order_by('-created_at')
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

# ORDER ITEM
class OrderItemViewSet(viewsets.ModelViewSet):
    queryset = OrderItem.objects.all()
    serializer_class = OrderItemSerializer
    permission_classes = [permissions.IsAuthenticated]

# CONTACT MESSAGE
class ContactMessageViewSet(viewsets.ModelViewSet):
    queryset = ContactMessage.objects.all().order_by('-created_at')
    serializer_class = ContactMessageSerializer
    permission_classes = [permissions.AllowAny]

# NEWSLETTER SUBSCRIBER
class NewsletterSubscriberViewSet(viewsets.ModelViewSet):
    queryset = NewsletterSubscriber.objects.all().order_by('-subscribed_at')
    serializer_class = NewsletterSubscriberSerializer
    permission_classes = [permissions.AllowAny]
