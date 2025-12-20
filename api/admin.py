from django.contrib import admin
from .models import Product, Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('price_at_purchase',)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'price', 'created_time')
    search_fields = ('name',)
    list_filter = ('created_time',)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'order_number', 'total_price', 'status', 'customer_name', 'created_time')
    search_fields = ('order_number', 'customer_name', 'customer_email')
    list_filter = ('status', 'created_time')
    readonly_fields = ('created_time', 'updated_time')
    inlines = [OrderItemInline]


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'product', 'quantity', 'price_at_purchase')
    list_filter = ('order', 'product')
