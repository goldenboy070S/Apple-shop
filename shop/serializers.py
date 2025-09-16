from rest_framework import serializers
from .models import (
    User, Category, Product, ProductImage, Review,
    Cart, CartItem, Order, OrderItem, ContactMessage, NewsletterSubscriber
)


class UserProfileSerializer(serializers.ModelSerializer):
    phone_number = serializers.CharField(required=True)
    password_confirmation = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'})

    class Meta:
        model = User
        fields = ['username', 'phone_number', 'password', 'password_confirmation', 'first_name', 'last_name'  
        ]
        extra_kwargs = {
            'password': {'write_only': True, 'style': {'input_type': 'password'}},
            'password_confirmation': {'write_only': True, 'style': {'input_type': 'password'}},
        }

    def validate_phone_number(self, value):
        if User.objects.filter(phone_number=value).exists():
            raise serializers.ValidationError("Bu telefon raqam allaqachon ro‘yxatdan o‘tgan.")
        return value
    
    def validate(self, data):
        if data['password'] != data['password_confirmation']:
            raise serializers.ValidationError({"password": "Passwords do not match."})
        return data

    def create(self, validated_data):
        validated_data.pop('password_confirmation')  
        password = validated_data.pop('password')

        user = User(**validated_data)
        user.set_password(password)  
        if user.is_superuser:
            user.is_active = True
        else:
            user.is_active = False
        user.save()
        return user


class PhoneNumberField(serializers.CharField):
    def to_internal_value(self, data):
        data = super().to_internal_value(data)
        from .utils import validate_priority_phone_number
        validate_priority_phone_number(data)
        return data
    

class SendVerificationCodeSerializer(serializers.Serializer):
    phone_number = serializers.CharField()

    def validate_phone_number(self, value):
        return value


class VerifyCodeSerializer(serializers.Serializer):
    phone_number = serializers.CharField()
    auth_code = serializers.CharField()

    def validate_phone_number(self, value):
        return value

    def validate_auth_code(self, value):
        return value
    
class SendResetCodeSerializer(serializers.Serializer):
    phone_number = serializers.CharField()

    def validate_phone_number(self, value):

        return value


class ResetPasswordSerializer(serializers.Serializer):
    phone_number = serializers.CharField()
    auth_code = serializers.CharField()
    new_password = serializers.CharField()

    def validate_phone_number(self, value):
        return value

    def validate_auth_code(self, value):
        return value

    def validate_new_password(self, value):
        return value



class ChangePhoneRequestSerializer(serializers.Serializer):
    new_phone_number = PhoneNumberField()
    

    def validate_new_phone_number(self, value):
        normalized = value.replace(' ', '').replace('-', '')
        from .utils import validate_priority_phone_number
        validate_priority_phone_number(normalized)

        if User.objects.filter(phone_number=normalized).exists():
            raise serializers.ValidationError("Bu raqam allaqachon ro'yxatdan o'tgan.")

        return normalized
    

class ConfirmPhoneChangeSerializer(serializers.Serializer):
    auth_code = serializers.CharField()

    def validate(self, data):
        user = self.context['request'].user
        if not user.temp_phone_number:
            raise serializers.ValidationError("Avval telefon raqam o'zgartirishni boshlang.")
        if user.auth_code != data['auth_code']:
            raise serializers.ValidationError("Tasdiqlash kodi noto‘g‘ri.")
        return data


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = '__all__'


class ProductSerializer(serializers.ModelSerializer):
    gallery = ProductImageSerializer(many=True, read_only=True)
    category = CategorySerializer(read_only=True)

    class Meta:
        model = Product
        fields = '__all__'


class ReviewSerializer(serializers.ModelSerializer):
    user = UserProfileSerializer(read_only=True)

    class Meta:
        model = Review
        fields = '__all__'


class CartItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)

    class Meta:
        model = CartItem
        fields = '__all__'


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)

    class Meta:
        model = Cart
        fields = '__all__'


class OrderItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)

    class Meta:
        model = OrderItem
        fields = '__all__'


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    user = UserProfileSerializer(read_only=True)

    class Meta:
        model = Order
        fields = '__all__'


class ContactMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactMessage
        fields = '__all__'


class NewsletterSubscriberSerializer(serializers.ModelSerializer):
    class Meta:
        model = NewsletterSubscriber
        fields = '__all__'
