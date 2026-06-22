"""
Management command to initialize sample data
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from api.models import (
    Outlet, Category, MenuItem, Customer, Order, OrderItem
)
from decimal import Decimal
import random


class Command(BaseCommand):
    help = 'Initialize sample data for the ERP system'

    def handle(self, *args, **options):
        # Create superuser
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@leez.com',
                password='admin123'
            )
            self.stdout.write(self.style.SUCCESS('Created admin user'))

        # Create outlets
        outlets = []
        outlet_data = [
            {'name': 'Ali Colony, Indore', 'city': 'Indore', 'phone': '9876543210'},
            {'name': 'Kadar Colony, Indore', 'city': 'Indore', 'phone': '9876543211'},
            {'name': 'Khajrana, Indore', 'city': 'Indore', 'phone': '9876543212'},
        ]
        
        for data in outlet_data:
            outlet, created = Outlet.objects.get_or_create(
                name=data['name'],
                defaults={
                    'address': f'{data["name"]}, {data["city"]}',
                    'city': data['city'],
                    'state': 'Madhya Pradesh',
                    'pincode': '452001',
                    'phone': data['phone'],
                    'status': 'active'
                }
            )
            outlets.append(outlet)
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created outlet: {outlet.name}'))

        # Create categories
        category_names = ['Burgers', 'Sandwiches', 'Combos', 'Sides', 'Beverages', 'Desserts']
        categories = []
        
        for outlet in outlets:
            for cat_name in category_names:
                category, created = Category.objects.get_or_create(
                    outlet=outlet,
                    name=cat_name,
                    defaults={'is_active': True}
                )
                categories.append(category)
                if created:
                    self.stdout.write(self.style.SUCCESS(f'Created category: {cat_name}'))

        # Create menu items
        menu_items_data = [
            {'name': 'Chicken Burger', 'price': 80, 'type': 'burger', 'veg': False},
            {'name': 'Chicken Cheese Burger', 'price': 90, 'type': 'burger', 'veg': False},
            {'name': 'Tandoori Burger', 'price': 100, 'type': 'burger', 'veg': False},
            {'name': 'Leez Special Burger', 'price': 120, 'type': 'burger', 'veg': False},
            {'name': 'Veg Corn Mayo', 'price': 70, 'type': 'sandwich', 'veg': True},
            {'name': 'Chicken Mayo', 'price': 80, 'type': 'sandwich', 'veg': False},
            {'name': 'French Fries', 'price': 50, 'type': 'sides', 'veg': True},
            {'name': 'Crunchy Chicken Stick', 'price': 60, 'type': 'sides', 'veg': False},
            {'name': 'Soft Drink', 'price': 30, 'type': 'beverage', 'veg': True},
            {'name': 'Lollipop Combo', 'price': 180, 'type': 'combo', 'veg': False},
        ]
        
        for outlet in outlets:
            burger_category = Category.objects.get(outlet=outlet, name='Burgers')
            for item_data in menu_items_data[:4]:
                MenuItem.objects.get_or_create(
                    outlet=outlet,
                    name=item_data['name'],
                    defaults={
                        'category': burger_category,
                        'base_price': Decimal(item_data['price']),
                        'item_type': item_data['type'],
                        'is_veg': item_data['veg'],
                        'is_active': True,
                    }
                )
            self.stdout.write(self.style.SUCCESS(f'Created menu items for {outlet.name}'))

        # Create customers
        customer_names = [
            ('Aiman Verma', '9876543220'),
            ('Rahul Sharma', '9876543221'),
            ('Zainab Khan', '9876543222'),
            ('Swaggy Order', '9876543223'),
            ('Neha Pandar', '9876543224'),
        ]
        
        for outlet in outlets:
            for name, phone in customer_names:
                Customer.objects.get_or_create(
                    outlet=outlet,
                    phone=phone,
                    defaults={
                        'name': name,
                        'customer_type': 'regular',
                        'is_active': True,
                    }
                )
            self.stdout.write(self.style.SUCCESS(f'Created customers for {outlet.name}'))

        self.stdout.write(self.style.SUCCESS('Successfully initialized sample data'))
