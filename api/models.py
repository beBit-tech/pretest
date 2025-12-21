from django.db import models


# Create your models here.
class Order(models.Model):
    order_number = models.IntegerField(("Order-number"))
    total_price = models.DecimalField(("Total-price"), max_digits=5, decimal_places=2)
    created_time = models.DateTimeField(("Created-time"), auto_now=True, auto_now_add=False)

class Product(models.Model):
    product_name = models.CharField(("Product-name"), max_length=10)
    product_number = models.IntegerField(("Product-number"))
    product_sold = models.IntegerField(("Product-sold"), default=0)

class OrderItem(models.Model):
    order = models.ForeignKey("Order", on_delete=models.CASCADE)
    product = models.ForeignKey("Product", on_delete=models.CASCADE)