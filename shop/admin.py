from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.translation import gettext_lazy as _
from .models import (
    User, Category, Product, ProductImage, Review,
    Cart, CartItem, Order, Delivery, OrderItem,
    ContactMessage, NewsletterSubscriber
)
from django.utils.html import format_html

# Inline classes for related models
class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ('image', 'image_preview')
    readonly_fields = ('image_preview',)

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="max-height: 100px;"/>', obj.image.url)
        return "No Image"
    image_preview.short_description = 'Rasm'

class ReviewInline(admin.TabularInline):
    model = Review
    extra = 0
    fields = ('user', 'rating', 'comment', 'created_at')
    readonly_fields = ('created_at',)

class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    fields = ('product', 'quantity')

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    fields = ('product', 'quantity', 'price')
    readonly_fields = ('price',)

# Admin classes
class CustomUserAdmin(UserAdmin):
    model = User
    list_display = ['username', 'first_name', 'last_name', 'phone_number', 'avatar_preview'] 
    search_fields = ('username', 'first_name', 'last_name')
    ordering = ('username',)


    add_fieldsets = (  # Yangi foydalanuvchi qo‘shish uchun maydonlar
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'phone_number', 'password1', 'password2', 'first_name', 'last_name'),
        }),
    )

    def avatar_preview(self, obj):
        if obj.avatar:
            return format_html('<img src="{}" style="max-height: 100px;"/>', obj.avatar.url)
        return "No Avatar"
    avatar_preview.short_description = 'Avatar'

admin.site.register(User, CustomUserAdmin)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'image_preview')
    search_fields = ('name',)
    prepopulated_fields = {'name': ('name',)}

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="max-height: 100px;"/>', obj.image.url)
        return "No Image"
    image_preview.short_description = 'Rasm'

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'discount_price', 'stock', 'is_new', 'is_in_stock', 'created_at')
    search_fields = ('name', 'description')
    list_filter = ('category', 'is_new', 'created_at')
    prepopulated_fields = {'slug': ('name',)}
    inlines = [ProductImageInline, ReviewInline]
    list_editable = ('price', 'discount_price', 'stock', 'is_new')
    readonly_fields = ('created_at',)

# @admin.register(ProductImage)
# class ProductImageAdmin(admin.ModelAdmin):
#     list_display = ('product', 'image_preview')
#     search_fields = ('product__name',)
#     readonly_fields = ('image_preview',)

#     def image_preview(self, obj):
#         if obj.image:
#             return format_html('<img src="{}" style="max-height: 100px;"/>', obj.image.url)
#         return "No Image"
#     image_preview.short_description = 'Rasm'

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'user', 'rating', 'created_at')
    search_fields = ('product__name', 'user__username', 'comment')
    list_filter = ('rating', 'created_at')
    readonly_fields = ('created_at',)

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('user', 'created_at', 'total_items')
    search_fields = ('user__username',)
    inlines = [CartItemInline]
    readonly_fields = ('created_at',)

    def total_items(self, obj):
        return obj.items.count()
    total_items.short_description = 'Mahsulotlar soni'

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'full_name', 'status', 'total_price', 'is_paid', 'created_at')
    search_fields = ('user__username', 'full_name', 'address')
    list_filter = ('status', 'is_paid', 'created_at')
    inlines = [OrderItemInline]
    list_editable = ('status', 'is_paid')
    readonly_fields = ('created_at',)

@admin.register(Delivery)
class DeliveryAdmin(admin.ModelAdmin):
    list_display = ('order', 'method', 'payment_method', 'courier_price', 'is_paid', 'status', 'updated_at')
    search_fields = ('order__id',)
    list_filter = ('method', 'payment_method', 'status', 'is_paid')
    list_editable = ('status', 'is_paid')
    readonly_fields = ('updated_at',)

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'created_at')
    search_fields = ('name', 'email', 'message')
    list_filter = ('created_at',)
    readonly_fields = ('created_at',)

@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ('email', 'subscribed_at')
    search_fields = ('email',)
    list_filter = ('subscribed_at',)
    readonly_fields = ('subscribed_at',)

