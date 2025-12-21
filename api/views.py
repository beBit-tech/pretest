from django.shortcuts import render
from django.http import HttpResponseBadRequest, JsonResponse
from rest_framework.decorators import api_view
from .models import Order, Product, OrderItem
from django.db import transaction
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


@api_view(['POST'])
@check_token
def import_product(request):
    product_name = request.data.get("product_name")
    product_number = request.data.get("product_number")

    if not all([product_name, product_number]):
        return HttpResponseBadRequest("parameter invaild")
    else:
        new_product = Product.objects.create(
            product_name = product_name,
            product_number = product_number
        )
        return JsonResponse({
            "status" : "success",
            "id" : new_product.id,
            "product_name" : new_product.product_name,
            "product_number" : new_product.product_number,
            "product_sold" : new_product.product_sold,
        })

@api_view(['POST'])
@check_token
@transaction.atomic
def buy_product(request):
    order_number = request.data.get("order_number")
    product_name = request.data.get("product_name")
    buy_product_number = request.data.get("buy_product_number")

    if not all([order_number, product_name, buy_product_number]):
        return HttpResponseBadRequest("parameter invaild")
    else:
        try:
            product = Product.objects.get(product_name=product_name)
            order = Order.objects.get(order_number=order_number)
            new_orderItem = OrderItem.objects.create(
                order = order,
                product = product
            )
            if buy_product_number <= product.product_number - product.product_sold:
                product.product_number = product.product_number - buy_product_number
                product.product_sold = product.product_sold + buy_product_number
                product.save()
                return JsonResponse({"status": "success"})
            else:
                return HttpResponseBadRequest("product number don't enough")
        except Exception as e:
            return HttpResponseBadRequest(str(e))