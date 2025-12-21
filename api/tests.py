from django.test import TestCase
from rest_framework.test import APITestCase
from .models import Order, Product, OrderItem
from decimal import Decimal

# Create your tests here.
class OrderTestCase(APITestCase):
    def setUp(self):
        self.url = "/api/import-order/"

    def test_order_token_invalid(self):
        data = {
            "token": "error"
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.content.decode(), "token invaild")

    def test_order_para_invalid(self):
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

class ProductTestCase(APITestCase):
    def setUp(self):
        self.url = "/api/import-product/"

    def test_product_token_invalid(self):
        data = {
            "token": "error"
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.content.decode(), "token invaild")

    def test_product_para_invalid(self):
        data = {
            "token": "omni_pretest_token",
            "product_name" : "AAA"
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.content.decode(), "parameter invaild")

    def test_import_product_success(self):
        data = {
            "token": "omni_pretest_token",
            "product_name" : "AAA",
            "product_number" : 500
        }
        response = self.client.post(self.url, data, format='json')
        saved = Product.objects.first()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(saved.product_name, "AAA")
        self.assertEqual(saved.product_number, 500)

        
class BuyProductTestCase(APITestCase):
    def setUp(self):
        self.url = "/api/buy-product/"
        self.order = Order.objects.create(order_number=6000, total_price="200")
        self.product = Product.objects.create(product_name="TTT", product_number=100)

    def test_product_token_invalid(self):
        data = {
            "token": "error"
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.content.decode(), "token invaild")

    def test_buy_product_para_invalid(self):
        data = {
            "token": "omni_pretest_token",
            "order_number" : 123
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.content.decode(), "parameter invaild")

    def test_buy_product_successful(self):
        data = {
            "token": "omni_pretest_token",
            "order_number" : 6000,
            "product_name" : "TTT",
            "buy_product_number" : 20
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, 200)

    def test_over_buy(self):
        data = {
            "token": "omni_pretest_token",
            "order_number" : 6000,
            "product_name" : "TTT",
            "buy_product_number" : 2000
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.content.decode(), "product number don't enough")
