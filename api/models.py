from django.db import models


# Create your models here.
class Order(models.Model):
    order_number = models.IntegerField(("Order-number"))
    total_price = models.DecimalField(("Total-price"), max_digits=5, decimal_places=2)
    created_time = models.DateTimeField(("Created-time"), auto_now=True, auto_now_add=False)