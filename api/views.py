"""
API Views and ViewSets
"""

from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum, Q, Count, F
from django.utils import timezone
from datetime import datetime, timedelta
from django.contrib.auth.models import User

from .models import (
    Outlet, Category, MenuItem, Customer, Order, OrderItem,
    Inventory, Settlement, Expense, AuditLog
)
from .serializers import (
    UserSerializer, OutletSerializer, CategorySerializer,
    MenuItemSerializer, CustomerSerializer, OrderDetailSerializer,
    OrderListSerializer, OrderItemSerializer, InventorySerializer,
    SettlementSerializer, ExpenseSerializer, AuditLogSerializer
)


class OutletViewSet(viewsets.ModelViewSet):
    """Manage outlets/stores"""
    queryset = Outlet.objects.all()
    serializer_class = OutletSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'city', 'phone']
    ordering_fields = ['name', 'created_at']
    
    @action(detail=True, methods=['get'])
    def dashboard_summary(self, request, pk=None):
        """Get outlet dashboard summary"""
        outlet = self.get_object()
        today = timezone.now().date()
        
        orders_today = Order.objects.filter(outlet=outlet, created_at__date=today)
        
        data = {
            'outlet': OutletSerializer(outlet).data,
            'today': {
                'total_orders': orders_today.count(),
                'total_sales': float(orders_today.aggregate(Sum('total'))['total__sum'] or 0),
                'completed_orders': orders_today.filter(status='completed').count(),
                'pending_orders': orders_today.filter(status__in=['pending', 'confirmed', 'preparing']).count(),
            },
            'this_month': {
                'total_sales': float(
                    Order.objects.filter(
                        outlet=outlet,
                        created_at__year=today.year,
                        created_at__month=today.month
                    ).aggregate(Sum('total'))['total__sum'] or 0
                ),
                'total_orders': Order.objects.filter(
                    outlet=outlet,
                    created_at__year=today.year,
                    created_at__month=today.month
                ).count(),
            },
            'customers_count': Customer.objects.filter(outlet=outlet).count(),
            'active_tables': Order.objects.filter(
                outlet=outlet,
                order_type='dine_in',
                status__in=['pending', 'confirmed', 'preparing', 'ready']
            ).values('table_number').distinct().count(),
        }
        
        return Response(data)


class CategoryViewSet(viewsets.ModelViewSet):
    """Manage menu categories"""
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'outlet__name']
    
    def get_queryset(self):
        outlet_id = self.request.query_params.get('outlet_id')
        if outlet_id:
            return Category.objects.filter(outlet_id=outlet_id)
        return super().get_queryset()


class MenuItemViewSet(viewsets.ModelViewSet):
    """Manage menu items"""
    queryset = MenuItem.objects.all()
    serializer_class = MenuItemSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description', 'category__name']
    ordering_fields = ['name', 'base_price']
    
    def get_queryset(self):
        outlet_id = self.request.query_params.get('outlet_id')
        category_id = self.request.query_params.get('category_id')
        
        queryset = MenuItem.objects.all()
        
        if outlet_id:
            queryset = queryset.filter(outlet_id=outlet_id)
        if category_id:
            queryset = queryset.filter(category_id=category_id)
        
        return queryset


class CustomerViewSet(viewsets.ModelViewSet):
    """Manage customers"""
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'phone', 'email']
    ordering_fields = ['created_at', 'total_spent', 'loyalty_points']
    
    def get_queryset(self):
        outlet_id = self.request.query_params.get('outlet_id')
        if outlet_id:
            return Customer.objects.filter(outlet_id=outlet_id)
        return super().get_queryset()


class OrderItemViewSet(viewsets.ModelViewSet):
    """Manage order items (nested under orders)"""
    queryset = OrderItem.objects.all()
    serializer_class = OrderItemSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        order_id = self.request.query_params.get('order_id')
        if order_id:
            return OrderItem.objects.filter(order_id=order_id)
        return super().get_queryset()


class OrderViewSet(viewsets.ModelViewSet):
    """Manage orders"""
    queryset = Order.objects.all()
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['order_id', 'customer__name', 'customer__phone']
    ordering_fields = ['-created_at', 'total', 'status']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return OrderListSerializer
        return OrderDetailSerializer
    
    def get_queryset(self):
        outlet_id = self.request.query_params.get('outlet_id')
        status_filter = self.request.query_params.get('status')
        date_from = self.request.query_params.get('date_from')
        
        queryset = Order.objects.all()
        
        if outlet_id:
            queryset = queryset.filter(outlet_id=outlet_id)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        if date_from:
            queryset = queryset.filter(created_at__date__gte=date_from)
        
        return queryset
    
    def perform_create(self, serializer):
        order = serializer.save()
        # Generate order ID if not provided
        if not order.order_id:
            order.order_id = f"ORD-{order.id}-{timezone.now().strftime('%Y%m%d')}"
            order.save()
    
    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        """Update order status"""
        order = self.get_object()
        new_status = request.data.get('status')
        
        if new_status not in dict(Order.ORDER_STATUS):
            return Response(
                {'error': 'Invalid status'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        old_status = order.status
        order.status = new_status
        
        if new_status == 'completed':
            order.completed_at = timezone.now()
        
        order.save()
        
        return Response({
            'status': 'Order status updated',
            'old_status': old_status,
            'new_status': new_status
        })
    
    @action(detail=True, methods=['post'])
    def update_payment_status(self, request, pk=None):
        """Update payment status"""
        order = self.get_object()
        payment_status = request.data.get('payment_status')
        payment_method = request.data.get('payment_method')
        
        if payment_status not in dict(Order.PAYMENT_STATUS):
            return Response(
                {'error': 'Invalid payment status'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        order.payment_status = payment_status
        if payment_method:
            order.payment_method = payment_method
        order.save()
        
        return Response({
            'status': 'Payment status updated',
            'payment_status': payment_status
        })
    
    @action(detail=False, methods=['get'])
    def daily_summary(self, request):
        """Get daily sales summary"""
        outlet_id = request.query_params.get('outlet_id')
        date = request.query_params.get('date', timezone.now().date())
        
        orders = Order.objects.filter(created_at__date=date)
        
        if outlet_id:
            orders = orders.filter(outlet_id=outlet_id)
        
        summary = {
            'date': date,
            'total_orders': orders.count(),
            'completed_orders': orders.filter(status='completed').count(),
            'total_sales': float(orders.aggregate(Sum('total'))['total__sum'] or 0),
            'total_tax': float(orders.aggregate(Sum('tax'))['tax__sum'] or 0),
            'total_discount': float(orders.aggregate(Sum('discount'))['discount__sum'] or 0),
            'by_payment_method': {
                'cash': float(orders.filter(payment_method='cash').aggregate(Sum('total'))['total__sum'] or 0),
                'card': float(orders.filter(payment_method='card').aggregate(Sum('total'))['total__sum'] or 0),
                'upi': float(orders.filter(payment_method='upi').aggregate(Sum('total'))['total__sum'] or 0),
            },
            'by_order_type': {
                'dine_in': orders.filter(order_type='dine_in').count(),
                'takeaway': orders.filter(order_type='takeaway').count(),
                'delivery': orders.filter(order_type='delivery').count(),
            }
        }
        
        return Response(summary)


class InventoryViewSet(viewsets.ModelViewSet):
    """Manage inventory/stock"""
    queryset = Inventory.objects.all()
    serializer_class = InventorySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'supplier']
    ordering_fields = ['name', 'current_stock']
    
    def get_queryset(self):
        outlet_id = self.request.query_params.get('outlet_id')
        low_stock = self.request.query_params.get('low_stock')
        
        queryset = Inventory.objects.all()
        
        if outlet_id:
            queryset = queryset.filter(outlet_id=outlet_id)
        
        if low_stock == 'true':
            queryset = queryset.filter(current_stock__lte=F('minimum_stock'))
        
        return queryset


class SettlementViewSet(viewsets.ModelViewSet):
    """Manage daily settlements"""
    queryset = Settlement.objects.all()
    serializer_class = SettlementSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        outlet_id = self.request.query_params.get('outlet_id')
        if outlet_id:
            return Settlement.objects.filter(outlet_id=outlet_id)
        return super().get_queryset()
    
    @action(detail=False, methods=['post'])
    def create_settlement(self, request):
        """Create daily settlement"""
        outlet_id = request.data.get('outlet_id')
        
        if not outlet_id:
            return Response(
                {'error': 'outlet_id required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        outlet = Outlet.objects.get(id=outlet_id)
        today = timezone.now().date()
        
        orders = Order.objects.filter(outlet=outlet, created_at__date=today)
        
        settlement = Settlement.objects.create(
            outlet=outlet,
            total_orders=orders.count(),
            total_sales=orders.aggregate(Sum('total'))['total__sum'] or 0,
            total_tax=orders.aggregate(Sum('tax'))['tax__sum'] or 0,
            total_discount=orders.aggregate(Sum('discount'))['discount__sum'] or 0,
            cash_collected=orders.filter(payment_method='cash').aggregate(Sum('total'))['total__sum'] or 0,
            card_collected=orders.filter(payment_method='card').aggregate(Sum('total'))['total__sum'] or 0,
            upi_collected=orders.filter(payment_method='upi').aggregate(Sum('total'))['total__sum'] or 0,
            settled_by=request.user,
        )
        
        settlement.closing_balance = settlement.total_sales
        settlement.save()
        
        return Response(SettlementSerializer(settlement).data)


class ExpenseViewSet(viewsets.ModelViewSet):
    """Manage expenses"""
    queryset = Expense.objects.all()
    serializer_class = ExpenseSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['category', 'description']
    ordering_fields = ['-expense_date', 'category', 'amount']
    
    def get_queryset(self):
        outlet_id = self.request.query_params.get('outlet_id')
        category = self.request.query_params.get('category')
        
        queryset = Expense.objects.all()
        
        if outlet_id:
            queryset = queryset.filter(outlet_id=outlet_id)
        if category:
            queryset = queryset.filter(category=category)
        
        return queryset
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """View audit logs (read-only)"""
    queryset = AuditLog.objects.all()
    serializer_class = AuditLogSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['user__username', 'action', 'model_name']
    ordering_fields = ['-created_at']
    
    def get_queryset(self):
        user_id = self.request.query_params.get('user_id')
        action = self.request.query_params.get('action')
        
        queryset = AuditLog.objects.all()
        
        if user_id:
            queryset = queryset.filter(user_id=user_id)
        if action:
            queryset = queryset.filter(action=action)
        
        return queryset
