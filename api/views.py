from django.shortcuts import render
from django.http import HttpResponseBadRequest, JsonResponse
from rest_framework.decorators import api_view
from .models import Order
# Create your views here.


ACCEPTED_TOKEN = ('omni_pretest_token')

def check_token(func):
    def func1(request):
        token = request.data.get("token")
        if token != ACCEPTED_TOKEN:
            return HttpResponseBadRequest("token invaild")
        return func(request)
    return func1

@api_view(['POST'])
@check_token
def import_order(request):
    order_number = request.data.get("order_number")
    total_price = request.data.get("total_price")

    if not all([order_number, total_price]):
        return HttpResponseBadRequest("parameter invaild")
    else:
        new_order = Order.objects.create(
            order_number = order_number,
            total_price = total_price
        )
        return JsonResponse({
            "status" : "success",
            "id" : new_order.id,
            "order_number" : new_order.order_number,
            "total_price" : new_order.total_price,
            "created_time" : new_order.created_time,
        })
