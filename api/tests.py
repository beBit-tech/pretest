from django.test import TestCase
from rest_framework.test import APITestCase
from .models import Order
from decimal import Decimal

# Create your tests here.
class OrderTestCase(APITestCase):
    def setUp(self):
        self.url = "/api/import-order/"

    def test_token_invalid(self):
        data = {
            "token": "error"
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.content.decode(), "token invaild")

    def test_para_invalid(self):
        data = {
            "token": "omni_pretest_token",
            "order_number" : 200
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.content.decode(), "parameter invaild")

    def test_import_order_success(self):
        data = {
            "token": "omni_pretest_token",
            "order_number" : 50,
            "total_price" : "300.12"
        }
        response = self.client.post(self.url, data, format='json')
        saved = Order.objects.first()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(saved.order_number, 50)
        self.assertEqual(saved.total_price, Decimal("300.12"))
