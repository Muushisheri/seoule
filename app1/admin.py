from django.contrib import admin
from .models import Cart, Customer, Look, Order, Product, Seller


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'email')
    search_fields = ('name', 'email')


@admin.register(Seller)
class SellerAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'email', 'gst_number', 'is_gst_verified', 'created_at')
    list_filter = ('is_gst_verified',)
    search_fields = ('name', 'email', 'gst_number')


@admin.register(Look)
class LookAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'seller', 'color_1_name', 'color_2_name', 'color_3_name', 'created_at')
    search_fields = ('title', 'seller__name')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'category', 'price', 'quantity', 'seller', 'look')
    list_filter = ('category',)
    search_fields = ('name', 'seller__name')


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'product', 'selected_color', 'qty')
    search_fields = ('customer__name', 'product__name', 'selected_color')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'total', 'created_at')
    search_fields = ('customer__name', 'address')