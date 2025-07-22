from django.db import models
from django import forms
from django.utils.timezone import now

class Order(models.Model):
    order_number = models.PositiveIntegerField(null = False)
    total_price = models.PositiveIntegerField(null = False)
    created_time = models.DateTimeField(default = now)
    
class PostForm(forms.Form):
    order_number = forms.IntegerField(max_value=None,min_value=1,required=True)
    total_price  = forms.IntegerField(max_value=None,min_value=1,required=True)

class Inserted:
    def __init__(self,order_number,total_price):
        self.order_number = order_number
        self.total_price = total_price
    def saveValues(self):
        o = Order(order_number = self.order_number, 
                  total_price = self.total_price)
        o.save()


