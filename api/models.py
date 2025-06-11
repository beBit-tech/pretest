from django.db import models
from django.core.validators import MinValueValidator

class Order(models.Model):

	order_number = models.BigAutoField(primary_key=True)
	total_price = models.PositiveIntegerField()
	created_time = models.DateTimeField(auto_now_add=True, db_index=True)
	customer_name = models.CharField(max_length=50)

	def __str__(self):
		return f'{self.order_number:08d}'

class Product(models.Model):

	product_number = models.BigAutoField(primary_key=True)
	name = models.CharField(max_length=50, unique=True)
	price = models.PositiveIntegerField()
	created_time = models.DateTimeField(auto_now_add=True)

	def __str__(self):
		return self.name

class OrderItem(models.Model):

	order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
	product = models.ForeignKey(Product, on_delete=models.PROTECT)
	quantity = models.PositiveIntegerField(
		validators=[MinValueValidator(1)]
	)
	price = models.PositiveIntegerField()

	def __str__(self):
		return f"{self.product.name} x {self.quantity}"