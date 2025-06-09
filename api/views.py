from django.shortcuts import render
from django.http import HttpResponseBadRequest
from rest_framework.decorators import api_view
from rest_framework.response import Response  # 使用 DRF Response
from rest_framework import status
from .models import Order
from functools import wraps
from django.db import transaction

ACCEPTED_TOKEN = ('omni_pretest_token')

def require_token_auth(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        auth_header = request.headers.get('Authorization', '')
        if not auth_header.startswith('Bearer ') or auth_header[7:] != ACCEPTED_TOKEN:
            return Response({
                'status': 'error',
                'message': 'Invalid or missing access token'
            }, status=status.HTTP_401_UNAUTHORIZED)
        return view_func(request, *args, **kwargs)
    return wrapper

@api_view(['POST'])
@require_token_auth
def import_order(request):

    try:
    	with transaction.atomic():

    		items_data = request.data.get('items', [])
    		total_price = 0
            order = Order(total_price=0)
            order.full_clean()
            order.save()
    		
    		if not items_data:
                return Response({
                    'status': 'error',
                    'message': 'offer at least one product name please!'
                }, status=status.HTTP_400_BAD_REQUEST)

            for item_data in items_data:
            	if not product_name or not quantity:
                    return Response({
                        'status': 'error',
                        'message': f'miss information，receive: product_name={product_name}, quantity={quantity}'
                    }, status=status.HTTP_400_BAD_REQUEST)

                #check if product exist
                try:
                	product = Product.objects.get(name=product_name)
                except Product.DoesNotExist:
                	return Response({
                        'status': 'error',
                        'message': f'product name "{product_name}" does not exist in product model'
                    }, status=status.HTTP_400_BAD_REQUEST)
                
                #check value > 0
                try:
                    quantity = int(item_data.get('quantity'))
                    if quantity < 1:
                        raise ValueError
                except (ValueError, TypeError):
                    return Response({
                        'status': 'error',
                        'message': f'quantity {quantity} should be positive'
                    }, status=status.HTTP_400_BAD_REQUEST)

                total_price += product.price * quantity

                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=quantity,
                    price_snapshot=product.price
                )

            order.total_price = total_price
            order.save()

        return Response({
            'status': 'success',
            'order_number': f'{order.order_number:08d}',
            'total_price': order.total_price,
            'created_time': order.created_time.isoformat(),
            'items': [
                    {
                        'product_number': item.product.product_number,
                        'product_name': item.product.name,
                        'quantity': item.quantity,
                        'price': item.price
                    } for item in order.items.all()
                ],
            'message': 'order created success'
        }, status=status.HTTP_200_OK)
    except Exception as e:
    	return Response({
            'status': 'error',
            'message': str(e)
        }, status=status.HTTP_400_BAD_REQUEST)
    