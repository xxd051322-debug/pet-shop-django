from django.contrib import admin
from .models import Product, CustomerProfile, Order, StockMovement


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'category', 'price', 'stock')
    list_filter = ('category',)
    search_fields = ('name', 'suitable_for', 'purpose')


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'delivery_address')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'client', 'date', 'status', 'total_sum', 'delivery_address')
    list_filter = ('status', 'date')
    search_fields = ('client__username', 'delivery_address')


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ('id', 'product', 'movement_type', 'quantity', 'operator', 'date', 'remark')
    list_filter = ('movement_type', 'date')