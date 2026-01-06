from django.db import models


# Create your models here.
class Order(models.Model):
    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("PAID", "Paid"),
        ("CANCELLED", "Cancelled"),
    ]

    order_number = models.CharField(max_length=255, unique=True)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    created_time = models.DateTimeField(auto_now_add=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="PENDING")
    email = models.EmailField(null=True, blank=True)

    def __str__(self):
        
        return self.order_number
    
    #計算總金額
    def calculate_total(self):    

        return sum(item.subtotal() for item in self.items.all())
    

class Product(models.Model):
    title = models.CharField(max_length=100)
    sku = models.CharField(max_length=50, unique=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    is_active = models.BooleanField(default=True) # 商品下架


    def __str__(self):
        return f"{self.title} ({self.sku})"


class OrderItem(models.Model):
    order = models.ForeignKey(Order,related_name="items",on_delete=models.CASCADE)
    product = models.ForeignKey(Product,on_delete=models.PROTECT)

    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.product.title} x {self.quantity}"
    
    #計算單一品項小計
    def subtotal(self):
        return self.unit_price * self.quantity
