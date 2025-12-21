from django.shortcuts import render
from django.http import HttpResponseBadRequest, JsonResponse
from rest_framework.decorators import api_view
from .models import Order
# Create your views here.


ACCEPTED_TOKEN = ('omni_pretest_token')


@api_view(['POST'])
def import_order(request):
    token = request.data.get("token")
    order_number = request.data.get("order_number")
    total_price = request.data.get("total_price")

    if token != ACCEPTED_TOKEN:
        return HttpResponseBadRequest("token invaild")
    elif not all([order_number, total_price]):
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
