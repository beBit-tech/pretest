from django.contrib import admin
from api.models import Order

##Register your models here.
class orderAdmin(admin.ModelAdmin):
    list_display =(
        'id','order_number','total_price','created_time'
    )
admin.site.register(Order,orderAdmin)
