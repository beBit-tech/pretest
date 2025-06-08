from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from .models import Order

# Create your tests here.
class OrderTestCase(APITestCase):
	# Add your testcase here
	def setUp(self):
		self.valid_token = 'omni_pretest_token'
		self.url = reverse('import_order')
		print(f"Running setUp for {self._testMethodName}")

	def test_successful_order_creation(self):
		"""測試使用有效 token 和資料成功創建訂單"""
		headers = {'HTTP_AUTHORIZATION': f'Bearer {self.valid_token}'}
		data = {'amount': 100}
		#simulate post request
		response = self.client.post(self.url, data, format='json', **headers)
		response_data = response.data
		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.assertEqual(response_data['status'], 'success')
		self.assertEqual(response_data['total_price'], data['amount'])
		self.assertIn('order_number', response_data)
		self.assertIn('created_time', response_data)

		# 驗證資料庫中的訂單
		order = Order.objects.get(order_number=int(response_data['order_number']))
		self.assertEqual(order.total_price, data['amount'])

	def test_invalid_token(self):
		
		headers = {'HTTP_AUTHORIZATION': 'Bearer wrong_token'}
		data = {'amount': 100}
		response = self.client.post(self.url, data, format='json', **headers)
		self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
		self.assertEqual(response.data['status'], 'error')
		self.assertEqual(response.data['message'], 'Invalid or missing access token')


	def test_missing_token(self):
		
		data = {'amount': 100}
		response = self.client.post(self.url, data, format='json')
		self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
		self.assertEqual(response.data['status'], 'error')
		self.assertEqual(response.data['message'], 'Invalid or missing access token')


	def test_invalid_amount_format(self):

		headers = {'HTTP_AUTHORIZATION': f'Bearer {self.valid_token}'}
		#case 1 wrong data type
		data = {'amount': 'xyz'}
		response = self.client.post(self.url, data, format='json', **headers)
		self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
		#case 2 wrong decimal_places
		data = {'amount': 100.05}
		response = self.client.post(self.url, data, format='json', **headers)
		self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
		#case 3 exceed max_digits
		data = {'amount': 99999999999}
		response = self.client.post(self.url, data, format='json', **headers)
		self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
		

	def test_missing_amount(self):

		headers = {'HTTP_AUTHORIZATION': f'Bearer {self.valid_token}'}
		data = {}
		response = self.client.post(self.url, data, format='json', **headers)
		self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


	def test_negative_amount(self):

		headers = {'HTTP_AUTHORIZATION': f'Bearer {self.valid_token}'}
		data = {'amount': -100}
		response = self.client.post(self.url, data, format='json', **headers)
		# order = Order.objects.get(order_number=int(response.data['order_number']))
		# print('neg price check:', order.total_price)
		self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

