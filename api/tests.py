from rest_framework.test import APITestCase
from .models import Order

# Create your tests here.
class OrderTestCase(APITestCase):
    
    def setUp(self):
        self.url = "/api/import-order/"
        self.token  = "omni_pretest_token"

    def test_create_order_success(self):
        data = {
            "access_token" : self.token,
            "order_number" : "ORDER001",
            "total_price" : "500"
        }

        response = self.client.post(self.url, data, format="json")

        self.assertEqual(response.status_code,201)
        self.assertEqual(response.data["message"], "success")
        self.assertTrue(Order.objects.filter(order_number = "ORDER001").exists())

    def test_invalid_token(self):
        data = {
            "access_token" : "wrong",
            "order_number" : "ORDER002",
            "total_price" : "500"
        }

        response = self.client.post(self.url, data, format="json")

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.data["message"], "Invalid token")

    def test_missing_fields(self):
        data = {
            "access_token" : self.token,
            "order_number" : "ORDER003"
        }

        response = self.client.post(self.url, data, format="json")

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["message"], "Missing fields")

    def test_price_not_numeric(self):
        data = {
            "access_token" : self.token,
            "order_number" : "ORDER004",
            "total_price" : "apple"
        }

        response = self.client.post(self.url, data, format="json")

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["message"], "total_price must be numeric")

    def test_duplicate_order(self):
        Order.objects.create(order_number="ORDER005", total_price=100)

        data = {
            "access_token" : self.token,
            "order_number" : "ORDER005",
            "total_price" : "100"
        }

        response = self.client.post(self.url, data, format="json")

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["message"], "Order already exists")

