from django.db import models
from django.core.validators import MinValueValidator
# Create your models here.
class Order(models.Model):
    
    order_number = models.BigAutoField(primary_key=True)
    total_price = models.DecimalField(
    	max_digits=10,
    	decimal_places=0,
    	validators=[MinValueValidator(0)]
    )
    created_time = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.order_number:08d}'