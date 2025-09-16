from django.db import models
from django.db import transaction
from django.core.exceptions import ValidationError
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.models import BaseUserManager
from .utils import generate_auth_code


class CustomUserManager(BaseUserManager):
    def _create_user(self, username, password, **extra_fields):
        """
        Oddiy foydalanuvchi yaratish metodini o‘zgartirmaymiz.
        """
        if not username:
            raise ValueError("Username may not be empty.")
        user = self.model(username=username, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, username, password=None, **extra_fields):
        """Oddiy foydalanuvchi yaratish uchun metod"""
        return self._create_user(username, password, **extra_fields)

    def create_superuser(self, username, password=None, **extra_fields):
        """Superuser yaratish metodini o'zgartirish"""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)  # faqat superuser uchun is_active=True
        return self._create_user(username, password, **extra_fields)


class Reklama(models.Model):
    """Reklama"""
    image = models.ImageField(upload_to='images/reklama/', verbose_name='Rasm')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Yaratilgan vaqt')

    def __str__(self):
        return 'Reklama'

    class Meta:
        verbose_name = 'Reklama'
        verbose_name_plural = 'Reklama'

# Foydalanuvchi
class User(AbstractUser):
    """Foydalanuvchi"""
    phone_number = models.CharField(max_length=20, unique=True, null=True, blank=True, verbose_name='Telefon raqami')
    temp_phone_number = models.CharField(max_length=25, blank=True, null=True)
    auth_code = models.CharField(max_length=6, null=True, blank=True)
    avatar = models.ImageField(upload_to='images/users/avatars/', blank=True, null=True, verbose_name='Avatar')

    objects = CustomUserManager()

    def __str__(self):
        return self.username
    
    def save(self, *args, **kwargs):
        if self.is_superuser:
            self.phone_number = None
        if not self.auth_code:  # Agar auth_code hali bo'sh bo'lsa, uni yaratish
            self.auth_code = generate_auth_code() 

        super().save(*args, **kwargs)

    class Meta:
        verbose_name = 'Foydalanuvchi'
        verbose_name_plural = 'Foydalanuvchilar'

# Kategoriya
class Category(models.Model):
    """Kategoriya"""
    name = models.CharField(max_length=50, verbose_name='Nomi')
    image = models.ImageField(upload_to='images/categories/', verbose_name='Rasm')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Kategoriya'
        verbose_name_plural = 'Kategoriyalar'

# Mahsulot
class Product(models.Model):
    """Mahsulot"""
    name = models.CharField(max_length=100, verbose_name='Nomi')
    slug = models.SlugField(unique=True)
    image = models.ImageField(upload_to='images/products/', verbose_name='Rasm')
    price = models.PositiveIntegerField(verbose_name='Narxi')
    discount_price = models.PositiveIntegerField(blank=True, null=True, verbose_name='Chegirma narxi')
    old_price = models.PositiveIntegerField(blank=True, null=True, verbose_name='Eski narxi')
    description = models.TextField(verbose_name='Tavsifi')
    like = models.BooleanField(default=False, verbose_name='Yoqtirilgan')
    rating = models.IntegerField(default=0, verbose_name='Reyting')
    is_new = models.BooleanField(default=False, verbose_name='Yangi mahsulot')
    stock = models.PositiveIntegerField(default=0, verbose_name='Ombordagi miqdor')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Yaratilgan vaqt')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products', verbose_name='Kategoriya')
   
    def __str__(self):
        return self.name

    def is_in_stock(self):
        return self.stock > 0

    class Meta:
        verbose_name = 'Mahsulot'
        verbose_name_plural = 'Mahsulotlar'

# Galereya rasmi
class ProductImage(models.Model):
    """Galereya rasmi"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='gallery', verbose_name='Mahsulot')
    image = models.ImageField(upload_to='images/products/gallery/', verbose_name='Rasm')

    def __str__(self):
        return f"{self.product.name} rasmi"

    class Meta:
        verbose_name = 'Mahsulot rasmi'
        verbose_name_plural = 'Mahsulot rasmlari'

# Fikr va reyting
class Review(models.Model):
    """Fikr va reyting"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews', verbose_name='Mahsulot')
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Foydalanuvchi')
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)], verbose_name='Reyting')
    comment = models.TextField(verbose_name='Izoh')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Yaratilgan vaqt')

    def __str__(self):
        return f"{self.user.username} - {self.product.name}"

    class Meta:
        verbose_name = 'Fikr'
        verbose_name_plural = 'Fikrlar'

# Savatcha
class Cart(models.Model):
    """Savatcha"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='cart', verbose_name='Foydalanuvchi')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Yaratilgan vaqt')

    def __str__(self):
        return f"{self.user.username} savatchasi"

    class Meta:
        verbose_name = 'Savatcha'
        verbose_name_plural = 'Savatchalar'

class CartItem(models.Model):
    """Savatcha mahsuloti"""
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items', verbose_name='Savatcha')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='Mahsulot')
    quantity = models.PositiveIntegerField(default=1, verbose_name='Soni')

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"

    class Meta:
        verbose_name = 'Savatcha mahsuloti'
        verbose_name_plural = 'Savatchadagi mahsulotlar'

# Buyurtma
class Order(models.Model):
    """Buyurtma"""
    STATUS_CHOICES = [
        ('pending', 'Kutilmoqda'),
        ('processing', 'Jarayonda'),
        ('shipped', 'Yuborilgan'),
        ('completed', 'Tugallangan'),
        ('cancelled', 'Bekor qilingan'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders', verbose_name='Foydalanuvchi')
    full_name = models.CharField(max_length=100, verbose_name='To‘liq ism')
    address = models.TextField(verbose_name='Manzil')
    phone = models.CharField(max_length=20, verbose_name='Telefon')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='Status')
    total_price = models.PositiveIntegerField(verbose_name='Jami narx')
    is_paid = models.BooleanField(default=False, verbose_name='To‘langanmi')
    payment_status = models.CharField(max_length=20, default='pending', verbose_name='To‘lov holati')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Yaratilgan vaqt')

    def __str__(self):
        return f"Buyurtma #{self.id} - {self.user.username}"

    class Meta:
        verbose_name = 'Buyurtma'
        verbose_name_plural = 'Buyurtmalar'

# Yetkazib berish (Yangi model)
class Delivery(models.Model):
    """Yetkazib berish"""
    DELIVERY_METHOD_CHOICES = [
        ('standard', 'Standart yetkazib berish'),
        ('express', 'Tez yetkazib berish'),
        ('pickup', 'Do‘kondan olib ketish'),
    ]

    PAYMENT_METHOD_CHOICES = [
        ('cash', 'Naqd'),
        ('card', 'Karta'),
        
    ]

    STATUS_CHOICES = [
        ('waiting', 'Kuryer kutmoqda'),
        ('on_way', 'Yolda'),
        ('delivered', 'Yetkazilgan'),
    ]

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='delivery', verbose_name='Buyurtma')
    method = models.CharField(max_length=20, choices=DELIVERY_METHOD_CHOICES, default='standard', verbose_name='Yetkazib berish usuli')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, default='cash', verbose_name='To‘lov turi')
    courier_price = models.PositiveIntegerField(default=0, verbose_name='Kuryer narxi')
    is_paid = models.BooleanField(default=False, verbose_name='Kuryer to‘langanmi')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='waiting', verbose_name='Yetkazish holati')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Yangilangan vaqt')

    def __str__(self):
        return f"Yetkazib berish - Buyurtma #{self.order.id}"

    class Meta:
        verbose_name = 'Yetkazib berish'
        verbose_name_plural = 'Yetkazib berishlar'

# Buyurtmadagi mahsulotlar
class OrderItem(models.Model):
    """Buyurtmadagi mahsulotlar"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items', verbose_name='Buyurtma')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='Mahsulot')
    quantity = models.PositiveIntegerField(verbose_name='Soni')
    price = models.PositiveIntegerField(verbose_name='Narxi')

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"

    def save(self, *args, **kwargs):
        with transaction.atomic():
            if self.pk is None:
                self.price = self.product.discount_price if self.product.discount_price else self.product.price
                if self.quantity > self.product.stock:
                    raise ValidationError(f"Mavjud ombor miqdori: {self.product.stock}")
                self.product.stock = max(0, self.product.stock - self.quantity)
                self.product.save()
            super().save(*args, **kwargs)
    def clean(self):
        if self.quantity > self.product.stock:
            raise ValidationError(f"Mavjud ombor miqdori: {self.product.stock}. Buyurtma miqdori undan ko'p bo'lmasligi kerak.")
    class Meta:
        verbose_name = 'Buyurtmadagi mahsulot'
        verbose_name_plural = 'Buyurtmadagi mahsulotlar'

# Kontakt
class ContactMessage(models.Model):
    """Kontakt"""
    name = models.CharField(max_length=100, verbose_name='Ism')
    email = models.EmailField(verbose_name='Email')
    message = models.TextField(verbose_name='Xabar')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Yaratilgan vaqt')

    def __str__(self):
        return f"{self.name} dan xabar"

    class Meta:
        verbose_name = 'Kontakt xabari'
        verbose_name_plural = 'Kontakt xabarlari'

# Obuna
class NewsletterSubscriber(models.Model):
    """Obuna"""
    email = models.EmailField(unique=True, verbose_name='Email')
    subscribed_at = models.DateTimeField(auto_now_add=True, verbose_name='Obuna vaqti')

    def __str__(self):
        return self.email

    class Meta:
        verbose_name = 'Obunachi'
        verbose_name_plural = 'Obunachilar'
