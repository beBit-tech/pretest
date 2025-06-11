from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from .models import Order, Product, OrderItem
import copy

class OrderTestCase(APITestCase):

	@classmethod
	def setUpTestData(cls):
		Product.objects.create(name='productA', price=250)
		Product.objects.create(name='productB', price=320)
		#excpected valid input
		cls.valid_data = {
			"customer_name": "userA",
			"items": [
				{
					"product_name": "productA",
					"quantity": 1,
					"price": 250
				},
				{
					"product_name": "productB",
					"quantity": 2,
					"price": 320
				}
			]
		}

	def setUp(self):
		self.valid_token = 'omni_pretest_token'
		self.url = reverse('import_order')
		print(f"Running setUp for {self._testMethodName}")


	def test_successful_order_creation(self):

		headers = {'HTTP_AUTHORIZATION': f'Bearer {self.valid_token}'}
		data = self.valid_data
		total_price = 0
		for item in data['items']:
			total_price += item['price']*item['quantity']
		#simulate post request
		response = self.client.post(self.url, data, format='json', **headers)
		self.assertEqual(response.status_code, status.HTTP_201_CREATED)
		self.assertEqual(response.data['customer_name'], data['customer_name'])
		self.assertEqual(response.data['total_price'], total_price)


		# 驗證資料庫中的訂單
		order = Order.objects.get(order_number=int(response.data['order_number']))
		self.assertEqual(order.total_price, total_price)
		print(f"resonse message: {response.data['message']}")
		check_data = {}
		check_data['customer_name'] = order.customer_name
		check_data['items'] = list()
		for item in order.items.all():
			check_data['items'].append({
					"product_name": item.product.name,
					"quantity": item.quantity,
					"price": item.price
				})
		self.assertEqual(self.valid_data, check_data)
		print('create order:', check_data)


	def test_missing_token(self):

		data = self.valid_data
		response = self.client.post(self.url, data, format='json')
		self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
		print(f"resonse message: {response.data['message']}")


	def test_invalid_token(self):
		
		headers = {'HTTP_AUTHORIZATION': 'Bearer wrong_token'}
		data = self.valid_data
		response = self.client.post(self.url, data, format='json', **headers)
		self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
		print(f"resonse message: {response.data['message']}")


	def test_missing_required_field(self):

		headers = {'HTTP_AUTHORIZATION': f'Bearer {self.valid_token}'}
		#missing customer name
		data = copy.deepcopy(self.valid_data)
		del data['customer_name']
		response = self.client.post(self.url, data, format='json', **headers)
		self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
		print("test missing customer_name")
		print(f"resonse message: {response.data['message']}")
		
		#missing items
		data = copy.deepcopy(self.valid_data)
		del data['items']
		response = self.client.post(self.url, data, format='json', **headers)
		self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
		print("test missing items")
		print(f"resonse message: {response.data['message']}")


	def test_invalid_data_formats(self):

		headers = {'HTTP_AUTHORIZATION': f'Bearer {self.valid_token}'}
		#invalid customer_name format
		data = copy.deepcopy(self.valid_data)
		data['customer_name'] = 123
		response = self.client.post(self.url, data, format='json', **headers)
		self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
		print("test invalid customer_name format")
		print(f"resonse message: {response.data['message']}")
		#invalid items format
		#invalid item product_name format
		data = copy.deepcopy(self.valid_data)
		data['items'][0]['product_name'] = 123
		response = self.client.post(self.url, data, format='json', **headers)
		self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
		print("test invalid product_name format")
		print(f"resonse message: {response.data['message']}")
		#invalid item quantity format
		data = copy.deepcopy(self.valid_data)
		data['items'][0]['quantity'] = 'xyz'
		response = self.client.post(self.url, data, format='json', **headers)
		self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
		print("test invalid item quantity format")
		print(f"resonse message: {response.data['message']}")
		#invalid item price format
		data = copy.deepcopy(self.valid_data)
		data['items'][0]['price'] = 'abc'
		response = self.client.post(self.url, data, format='json', **headers)
		self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
		print("test invalid item price format")
		print(f"resonse message: {response.data['message']}")


	def test_invalid_product_name(self):

		headers = {'HTTP_AUTHORIZATION': f'Bearer {self.valid_token}'}
		#productC does not exist
		data = copy.deepcopy(self.valid_data)
		data['items'][0]['product_name'] = 'productC'
		response = self.client.post(self.url, data, format='json', **headers)
		self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
		print(f"resonse message: {response.data['message']}")

	def test_invalid_price(self):

		headers = {'HTTP_AUTHORIZATION': f'Bearer {self.valid_token}'}
		#price is not match to the data in DB, the correct price should be 250
		data = copy.deepcopy(self.valid_data)
		data['items'][0]['price'] = 350
		response = self.client.post(self.url, data, format='json', **headers)
		self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
		print(f"resonse message: {response.data['message']}")












