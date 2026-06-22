"""
Tests for API endpoints
"""

from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.contrib.auth.models import User
from .models import Outlet, MenuItem, Order, Customer


class OutletAPITestCase(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)
        
        self.outlet = Outlet.objects.create(
            name='Test Outlet',
            address='123 Test St',
            phone='9999999999',
            city='Test City',
            state='Test State',
            pincode='123456',
            manager=self.user
        )
    
    def test_list_outlets(self):
        response = self.client.get('/api/outlets/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
    
    def test_create_outlet(self):
        data = {
            'name': 'New Outlet',
            'address': '456 New St',
            'phone': '8888888888',
            'city': 'New City',
            'state': 'New State',
            'pincode': '654321',
        }
        response = self.client.post('/api/outlets/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
    
    def test_outlet_dashboard_summary(self):
        response = self.client.get(f'/api/outlets/{self.outlet.id}/dashboard_summary/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('today', response.data)
        self.assertIn('this_month', response.data)


class OrderAPITestCase(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)
        
        self.outlet = Outlet.objects.create(
            name='Test Outlet',
            address='123 Test St',
            phone='9999999999',
            city='Test City',
            state='Test State',
            pincode='123456',
        )
        
        self.customer = Customer.objects.create(
            outlet=self.outlet,
            name='Test Customer',
            phone='7777777777'
        )
    
    def test_create_order(self):
        data = {
            'outlet': self.outlet.id,
            'customer': self.customer.id,
            'order_type': 'dine_in',
            'table_number': 1,
            'subtotal': 500,
            'tax': 50,
            'total': 550,
        }
        response = self.client.post('/api/orders/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
    
    def test_daily_summary(self):
        response = self.client.get(f'/api/orders/daily_summary/?outlet_id={self.outlet.id}')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('total_orders', response.data)
