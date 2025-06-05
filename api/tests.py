from django.test import TestCase
from rest_framework.test import APITestCase
from api.models import Order, Product
from rest_framework import status

# Create your tests here.
class OrderTestCase(APITestCase):
    def setUp(self):
        self.url = '/api/import-order/'
        self.valid_token = 'omni_pretest_token'
        self.invalid_token = 'bad_token'

    def test_import_order_success(self):
        data = {
            'token': self.valid_token,
            'order_number': 'A12345',
            'total_price': '1200.00',
            'products': [
                {'name': '產品X', 'price': '600.00'},
                {'name': '產品Y', 'price': '600.00'}
            ]
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(Product.objects.count(), 2)
        self.assertIn('order_id', response.data)

    def test_import_order_invalid_token(self):
        data = {
            'token': self.invalid_token,
            'order_number': 'A12345',
            'total_price': '1200.00'
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(response.data['error'], 'Invalid token')

    def test_import_order_missing_order_number(self):
        data = {
            'token': self.valid_token,
            'total_price': '1200.00',
            'products': []
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Missing order_number or total_price')

    def test_import_order_missing_total_price(self):
        data = {
            'token': self.valid_token,
            'order_number': 'A12345',
            'products': []
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Missing order_number or total_price')