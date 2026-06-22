"""
Models for Leez Burger House ERP System
"""

from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import datetime, timedelta


class Outlet(models.Model):
    """Store/Outlet model"""
    OUTLET_STATUS = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('closed', 'Closed'),
    ]
    
    name = models.CharField(max_length=255, unique=True)
    address = models.TextField()
    phone = models.CharField(max_length=20)
    email = models.EmailField(null=True, blank=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    pincode = models.CharField(max_length=10)
    
    manager = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='managed_outlets')
    status = models.CharField(max_length=20, choices=OUTLET_STATUS, default='active')
    
    opening_time = models.TimeField(default='10:00')
    closing_time = models.TimeField(default='23:00')
    
    gst_number = models.CharField(max_length=20, null=True, blank=True)
    fssai_license = models.CharField(max_length=50, null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name


class Category(models.Model):
    """Menu Category model"""
    outlet = models.ForeignKey(Outlet, on_delete=models.CASCADE, related_name='categories')
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    icon_url = models.URLField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['name']
        unique_together = ('outlet', 'name')
    
    def __str__(self):
        return f"{self.name} ({self.outlet.name})"


class MenuItem(models.Model):
    """Menu Item model"""
    ITEM_TYPE = [
        ('burger', 'Burger'),
        ('sandwich', 'Sandwich'),
        ('pizza', 'Pizza'),
        ('wrap', 'Wrap'),
        ('combo', 'Combo'),
        ('sides', 'Sides'),
        ('beverage', 'Beverage'),
        ('dessert', 'Dessert'),
    ]
    
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='items')
    outlet = models.ForeignKey(Outlet, on_delete=models.CASCADE, related_name='menu_items')
    
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    item_type = models.CharField(max_length=20, choices=ITEM_TYPE, default='burger')
    
    base_price = models.DecimalField(max_digits=10, decimal_places=2)
    is_veg = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    
    image_url = models.URLField(blank=True, null=True)
    prep_time_minutes = models.IntegerField(default=15)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
        unique_together = ('outlet', 'name')
    
    def __str__(self):
        return f"{self.name} (₹{self.base_price})"


class Customer(models.Model):
    """Customer model"""
    CUSTOMER_TYPE = [
        ('regular', 'Regular'),
        ('vip', 'VIP'),
        ('corporate', 'Corporate'),
    ]
    
    outlet = models.ForeignKey(Outlet, on_delete=models.CASCADE, related_name='customers')
    
    name = models.CharField(max_length=255)
    phone = models.CharField(max_length=20, unique=True)
    email = models.EmailField(blank=True, null=True)
    
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    
    customer_type = models.CharField(max_length=20, choices=CUSTOMER_TYPE, default='regular')
    loyalty_points = models.IntegerField(default=0)
    total_spent = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.phone})"


class Order(models.Model):
    """Order model"""
    ORDER_STATUS = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('preparing', 'Preparing'),
        ('ready', 'Ready'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    ORDER_TYPE = [
        ('dine_in', 'Dine In'),
        ('takeaway', 'Takeaway'),
        ('delivery', 'Delivery'),
    ]
    
    PAYMENT_STATUS = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]
    
    order_id = models.CharField(max_length=50, unique=True)
    outlet = models.ForeignKey(Outlet, on_delete=models.CASCADE, related_name='orders')
    customer = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True, related_name='orders')
    
    order_type = models.CharField(max_length=20, choices=ORDER_TYPE, default='dine_in')
    status = models.CharField(max_length=20, choices=ORDER_STATUS, default='pending')
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='pending')
    
    table_number = models.IntegerField(null=True, blank=True)  # For dine_in
    
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    payment_method = models.CharField(max_length=50, blank=True)  # cash, card, upi, etc.
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['status']),
            models.Index(fields=['outlet', '-created_at']),
        ]
    
    def __str__(self):
        return f"Order {self.order_id}"


class OrderItem(models.Model):
    """Individual items in an order"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    menu_item = models.ForeignKey(MenuItem, on_delete=models.SET_NULL, null=True, related_name='order_items')
    
    item_name = models.CharField(max_length=255)  # Store name in case item is deleted
    quantity = models.IntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_price = models.DecimalField(max_digits=12, decimal_places=2)
    
    special_instructions = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.quantity}x {self.item_name}"


class Inventory(models.Model):
    """Inventory/Stock management"""
    UNIT_CHOICES = [
        ('kg', 'Kilogram'),
        ('liter', 'Liter'),
        ('piece', 'Piece'),
        ('packet', 'Packet'),
        ('box', 'Box'),
    ]
    
    outlet = models.ForeignKey(Outlet, on_delete=models.CASCADE, related_name='inventory')
    
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    unit = models.CharField(max_length=20, choices=UNIT_CHOICES)
    
    current_stock = models.DecimalField(max_digits=10, decimal_places=2)
    minimum_stock = models.DecimalField(max_digits=10, decimal_places=2)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    
    supplier = models.CharField(max_length=255, blank=True)
    last_restocked = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ('outlet', 'name')
    
    def __str__(self):
        return f"{self.name} ({self.outlet.name})"


class Settlement(models.Model):
    """Daily settlement/closing"""
    outlet = models.ForeignKey(Outlet, on_delete=models.CASCADE, related_name='settlements')
    
    settlement_date = models.DateField(auto_now_add=True)
    opening_balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    total_orders = models.IntegerField(default=0)
    total_sales = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_tax = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_discount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    cash_collected = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    card_collected = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    upi_collected = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    closing_balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    variance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    settled_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-settlement_date']
        unique_together = ('outlet', 'settlement_date')
    
    def __str__(self):
        return f"Settlement {self.outlet.name} - {self.settlement_date}"


class Expense(models.Model):
    """Daily expenses tracking"""
    EXPENSE_CATEGORY = [
        ('salary', 'Salary'),
        ('utilities', 'Utilities'),
        ('rent', 'Rent'),
        ('supplies', 'Supplies'),
        ('maintenance', 'Maintenance'),
        ('marketing', 'Marketing'),
        ('other', 'Other'),
    ]
    
    outlet = models.ForeignKey(Outlet, on_delete=models.CASCADE, related_name='expenses')
    
    category = models.CharField(max_length=50, choices=EXPENSE_CATEGORY)
    description = models.TextField()
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    
    expense_date = models.DateField(auto_now_add=True)
    payment_method = models.CharField(max_length=50, blank=True)
    
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-expense_date']
    
    def __str__(self):
        return f"{self.category} - ₹{self.amount}"


class AuditLog(models.Model):
    """Audit trail for all important actions"""
    ACTION_CHOICES = [
        ('create', 'Create'),
        ('update', 'Update'),
        ('delete', 'Delete'),
        ('view', 'View'),
        ('login', 'Login'),
        ('logout', 'Logout'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='audit_logs')
    action = models.CharField(max_length=50, choices=ACTION_CHOICES)
    model_name = models.CharField(max_length=100)
    object_id = models.CharField(max_length=100)
    
    changes = models.JSONField(null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.action} {self.model_name} by {self.user}"
