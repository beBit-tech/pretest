from django.test import TestCase, Client
from django.urls import reverse
from django.conf import settings
from api.models import Order, Product
import json

class OrderApiTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.url = '/api/orders/' 
        
        self.valid_token = getattr(settings, 'API_AUTH_TOKEN', 'test_token')
        
        self.valid_payload = {
            "id": "ORD-002", 
            "price": 1000,
            "currency": "TWD",
            "products": [
                {"name": "Product A", "price": 500},
                {"name": "Product B", "price": 500}
            ]
        }

    def test_create_order_with_products(self):
        """測試建立包含產品的訂單"""
        response = self.client.post(
            self.url,
            data=json.dumps(self.valid_payload),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.valid_token}'
        )
        
        self.assertEqual(response.status_code, 200)
        
        order = Order.objects.get(order_number=self.valid_payload['id'])
        
        self.assertEqual(order.total_price, 1000)
        self.assertEqual(Product.objects.count(), 2)
        
        # 驗證關聯性
        self.assertEqual(order.products.count(), 2)
        product_names = [p.name for p in order.products.all()]
        self.assertIn("Product A", product_names)
        self.assertIn("Product B", product_names)

    def test_create_order_missing_auth(self):
        """測試未帶 Token"""
        response = self.client.post(
            self.url,
            data=json.dumps(self.valid_payload),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 401)

    def test_create_order_invalid_token(self):
        """測試錯誤 Token"""
        response = self.client.post(
            self.url,
            data=json.dumps(self.valid_payload),
            content_type='application/json',
            HTTP_AUTHORIZATION='Bearer WRONG_TOKEN'
        )
        self.assertEqual(response.status_code, 401)