"""
URL configuration for API endpoints
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'outlets', views.OutletViewSet, basename='outlet')
router.register(r'categories', views.CategoryViewSet, basename='category')
router.register(r'menu-items', views.MenuItemViewSet, basename='menu-item')
router.register(r'customers', views.CustomerViewSet, basename='customer')
router.register(r'orders', views.OrderViewSet, basename='order')
router.register(r'order-items', views.OrderItemViewSet, basename='order-item')
router.register(r'inventory', views.InventoryViewSet, basename='inventory')
router.register(r'settlements', views.SettlementViewSet, basename='settlement')
router.register(r'expenses', views.ExpenseViewSet, basename='expense')
router.register(r'audit-logs', views.AuditLogViewSet, basename='audit-log')

urlpatterns = [
    path('', include(router.urls)),
]
