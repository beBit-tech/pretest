from django.db import models

class Product(models.Model):
    name = models.CharField(max_length = 100)
    price = models.DecimalField(max_digits = 10, decimal_places = 2)

    def __str__(self):
        return self.name
    

class Order(models.Model):
    order_number = models.CharField(max_length = 50, unique = True)
    total_price = models.DecimalField(max_digits = 10, decimal_places = 2)
    created_time = models.DateTimeField()
    updated_time = models.DateTimeField()
    
    # 關聯 (一個訂單包含多個產品，一個產品可屬於多個訂單)
    products = models.ManyToManyField(Product, related_name = "orders")

    def __str__(self):
        return self.order_number



