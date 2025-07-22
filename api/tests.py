from django.test import TestCase, SimpleTestCase
from rest_framework.test import APITestCase
from api.models import Order, PostForm
from api import views 
import json

# SimpleTestCase不會連DB，所以速度比TestCase快

class TestSayHello(SimpleTestCase):
    def test_sayhello_contains_msg(self):
        res = self.client.get('/api/')
        self.assertContains(res,'Hello World! This is from DRF',status_code = 200)

class TestGreet(SimpleTestCase):
    def test_greet_contains_msg(self):
        name = 'john'
        res = self.client.get(f'/api/hello/{name}')
        msg = json.loads(res.content)  # res.content is json byte
        self.assertEqual(msg.get('msg'),f'Hi {name.capitalize()} ~ How are you doing today?')

class TestImport(SimpleTestCase):
    def test_import_html(self):
        res = self.client.get(f'/api/import-order/')        
        self.assertEqual(res.__dict__['template_name'],'import_order.html')

class TestFormValidation(SimpleTestCase):
    def test_postform_validation(self):
        n1, n2 = 76.1234, 100
        data = {'order_number': n1,'total_price':n2} # Data that should fail validation
        form = PostForm(data)
        # print(form.errors) ## -> Check for specific field errors
        self.assertFalse(form.is_valid())

class Test_Submit_Output(APITestCase):
    def setUp(self):
        self.n1, self.n2 = 6,8
        Order.objects.create(order_number = self.n1, total_price = self.n1)
        Order.objects.create(order_number = self.n2, total_price = self.n2)

    def test_output_order(self):
        res = self.client.get('/api/output-order/')
        dict_orders = json.loads(res.content).get('data') # res.content is json byte
        self.assertEqual(len(dict_orders),2)

        first, second = sorted(dict_orders,key = views.key2)
        self.assertEqual(first['fields']['order_number'], self.n1)
        self.assertEqual(second['fields']['order_number'], self.n2)