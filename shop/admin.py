
from django.contrib import admin
from .models import (
    Product,
    Address,
    Coupon,
    Order,
    OrderItem,
    WishlistItem,
    Review,
)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "name", "category", "brand", "price",
        "discount", "stock", "is_featured",
    )
    list_filter = ("category", "is_featured")
    search_fields = ("name", "brand", "description")
    list_editable = ("price", "discount", "stock", "is_featured")
    list_per_page = 25


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product", "quantity", "price")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "id", "user", "full_name", "total",
        "payment_method", "status", "created_at",
    )
    list_filter = ("status", "payment_method", "created_at")
    search_fields = ("full_name", "email", "phone", "user__username")
    list_editable = ("status",)
    readonly_fields = ("created_at",)
    inlines = [OrderItemInline]
    list_per_page = 25


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ("order", "product", "quantity", "price")
    list_filter = ("order__created_at",)
    search_fields = ("product__name", "order__id")


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ("full_name", "user", "city", "state", "is_default")
    list_filter = ("state", "is_default")
    search_fields = ("full_name", "user__username", "city", "pincode")


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = (
        "code", "discount_type", "discount_value",
        "active", "valid_from", "valid_until",
        "used_count", "usage_limit",
    )
    list_filter = ("active", "discount_type")
    search_fields = ("code",)


@admin.register(WishlistItem)
class WishlistItemAdmin(admin.ModelAdmin):
    list_display = ("user", "product", "created_at")
    search_fields = ("user__username", "product__name")


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("product", "user", "rating", "created_at")
    list_filter = ("rating", "created_at")
    search_fields = ("product__name", "user__username")
