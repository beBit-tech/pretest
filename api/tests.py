from django.test import TestCase
from rest_framework.test import APITestCase
from rest_framework import status
from .models import Product, Order, OrderItem


class OrderTestCase(APITestCase):

    def setUp(self):
        """建立測試資料"""
        self.product1 = Product.objects.create(
            name="測試商品1",
            price=100,
            description="測試商品描述1"
        )
        self.product2 = Product.objects.create(
            name="測試商品2",
            price=200,
            description="測試商品描述2"
        )
        self.valid_token = "omni_pretest_token"

    # API 測試
    def test_import_order_success(self):
        """測試成功建立訂單"""
        data = {
            'token': self.valid_token,
            'order_number': 'ORD-001',
            'total_price': 100,
            'customer_name': '王小明',
            'customer_email': 'test@example.com'
        }
        response = self.client.post('/api/import-order/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['order_number'], 'ORD-001')

    def test_import_order_with_products(self):
        """測試建立包含商品的訂單"""
        data = {
            'token': self.valid_token,
            'order_number': 'ORD-002',
            'total_price': 400,
            'products': [
                {'product_id': self.product1.id, 'quantity': 2},
                {'product_id': self.product2.id, 'quantity': 1}
            ]
        }
        response = self.client.post('/api/import-order/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(len(response.data['items']), 2)

    def test_import_order_invalid_token(self):
        """測試錯誤 token"""
        data = {
            'token': 'wrong_token',
            'order_number': 'ORD-003',
            'total_price': 100
        }
        response = self.client.post('/api/import-order/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_import_order_missing_token(self):
        """測試缺少 token"""
        data = {
            'order_number': 'ORD-004',
            'total_price': 100
        }
        response = self.client.post('/api/import-order/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_import_order_missing_required_fields(self):
        """測試缺少必填欄位"""
        data = {
            'token': self.valid_token,
            'order_number': 'ORD-005'
        }
        response = self.client.post('/api/import-order/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_import_order_duplicate_order_number(self):
        """測試重複的訂單號碼"""
        data = {
            'token': self.valid_token,
            'order_number': 'ORD-006',
            'total_price': 100
        }
        self.client.post('/api/import-order/', data, format='json')
        response = self.client.post('/api/import-order/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_import_order_nonexistent_product(self):
        """測試不存在的商品 ID"""
        data = {
            'token': self.valid_token,
            'order_number': 'ORD-007',
            'total_price': 100,
            'products': [
                {'product_id': 99999, 'quantity': 1}
            ]
        }
        response = self.client.post('/api/import-order/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    # 模型測試
    def test_order_model_creation(self):
        """測試 Order 模型建立"""
        order = Order.objects.create(
            order_number='ORD-MODEL-001',
            total_price=200,
            customer_name='測試客戶'
        )
        self.assertEqual(str(order), 'ORD-MODEL-001')
        self.assertEqual(order.status, 'pending')

    def test_product_model_creation(self):
        """測試 Product 模型建立"""
        product = Product.objects.create(
            name='新商品',
            price=300
        )
        self.assertEqual(str(product), '新商品')

    def test_order_item_creation(self):
        """測試 OrderItem 建立"""
        order = Order.objects.create(
            order_number='ORD-ITEM-001',
            total_price=100
        )
        item = OrderItem.objects.create(
            order=order,
            product=self.product1,
            quantity=2,
            price_at_purchase=self.product1.price
        )
        self.assertEqual(item.quantity, 2)
        self.assertEqual(item.get_subtotal(), 200)

    def test_order_calculate_total(self):
        """測試計算訂單總價"""
        order = Order.objects.create(
            order_number='ORD-CALC-001',
            total_price=0
        )
        OrderItem.objects.create(
            order=order,
            product=self.product1,
            quantity=2,
            price_at_purchase=self.product1.price
        )
        OrderItem.objects.create(
            order=order,
            product=self.product2,
            quantity=1,
            price_at_purchase=self.product2.price
        )
        calculated_total = order.calculate_total()
        self.assertEqual(calculated_total, 400)

    def test_order_str_method(self):
        """測試 Order __str__ 方法"""
        order = Order.objects.create(
            order_number='ORD-STR-001',
            total_price=100
        )
        self.assertEqual(str(order), 'ORD-STR-001')

    # 整合測試
    def test_complete_order_flow(self):
        """完整訂單流程測試"""
        # 1. 建立訂單
        data = {
            'token': self.valid_token,
            'order_number': 'ORD-FLOW-001',
            'total_price': 300,
            'customer_name': '完整測試',
            'products': [
                {'product_id': self.product1.id, 'quantity': 1},
                {'product_id': self.product2.id, 'quantity': 1}
            ]
        }
        response = self.client.post('/api/import-order/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        # 2. 檢查訂單是否建立
        order = Order.objects.get(order_number='ORD-FLOW-001')
        self.assertIsNotNone(order)

        # 3. 檢查 OrderItem 是否建立
        self.assertEqual(order.items.count(), 2)

        # 4. 檢查計算總價
        calculated = order.calculate_total()
        self.assertEqual(calculated, 300)
