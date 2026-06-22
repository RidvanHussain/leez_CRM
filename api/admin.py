"""
Django Admin Configuration
"""

from django.contrib import admin
from .models import (
    Outlet, Category, MenuItem, Customer, Order, OrderItem,
    Inventory, Settlement, Expense, AuditLog
)


@admin.register(Outlet)
class OutletAdmin(admin.ModelAdmin):
    list_display = ['name', 'city', 'phone', 'status', 'created_at']
    list_filter = ['status', 'city', 'created_at']
    search_fields = ['name', 'phone', 'city']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'outlet', 'is_active', 'created_at']
    list_filter = ['outlet', 'is_active', 'created_at']
    search_fields = ['name', 'outlet__name']


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ['name', 'outlet', 'category', 'base_price', 'is_veg', 'is_active']
    list_filter = ['outlet', 'category', 'is_veg', 'is_active', 'item_type']
    search_fields = ['name', 'outlet__name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['name', 'phone', 'outlet', 'customer_type', 'total_spent', 'created_at']
    list_filter = ['outlet', 'customer_type', 'is_active', 'created_at']
    search_fields = ['name', 'phone', 'email']
    readonly_fields = ['created_at', 'updated_at']


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_id', 'outlet', 'customer', 'status', 'payment_status', 'total', 'created_at']
    list_filter = ['outlet', 'status', 'payment_status', 'order_type', 'created_at']
    search_fields = ['order_id', 'customer__name', 'customer__phone']
    readonly_fields = ['order_id', 'created_at', 'updated_at', 'completed_at']
    inlines = [OrderItemInline]


@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'outlet', 'current_stock', 'minimum_stock', 'unit_price']
    list_filter = ['outlet', 'unit']
    search_fields = ['name', 'outlet__name', 'supplier']


@admin.register(Settlement)
class SettlementAdmin(admin.ModelAdmin):
    list_display = ['outlet', 'settlement_date', 'total_sales', 'total_orders', 'cash_collected']
    list_filter = ['outlet', 'settlement_date']
    search_fields = ['outlet__name']
    readonly_fields = ['created_at']


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ['outlet', 'category', 'amount', 'expense_date', 'created_by']
    list_filter = ['outlet', 'category', 'expense_date']
    search_fields = ['description', 'outlet__name']
    readonly_fields = ['created_at']


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'action', 'model_name', 'object_id', 'created_at']
    list_filter = ['action', 'model_name', 'created_at']
    search_fields = ['user__username', 'model_name', 'object_id']
    readonly_fields = ['created_at']
