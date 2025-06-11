from django.shortcuts import render
from django.http import HttpResponseBadRequest
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import Order, Product, OrderItem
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
    """
    Expected Input:
    - data: {
            "customer_name": 'userA',
            "items": [
                {
                    "product_name": "productA",
                    "quantity": 1,
                    "price": 250
                },
                {
                    "product_name": "productB",
                    "quantity": 2,
                    "price": 320
                }
            ]
        }
    """
    customer_name = request.data.get('customer_name')
    items_data = request.data.get('items')

    #check missing_required_field
    if customer_name is None:
        return Response({
                    'message': 'missing customer name'
                    }, 
                    status=status.HTTP_400_BAD_REQUEST)

    if items_data is None or not isinstance(items_data, list) or len(items_data) == 0: # 判斷資料格式
        return Response({
                    'message': 'missing product items'
                    }, 
                    status=status.HTTP_400_BAD_REQUEST)

    #check data format
    if not isinstance(customer_name, str):
        return Response({
                    'message': 'invalid format: customer_name'
                    }, 
                    status=status.HTTP_400_BAD_REQUEST)
    #check column of items for column existence, data format, data constrain
    product_items = []
    total_price = 0
    for item in items_data:
        product_name = item['product_name']
        quantity = item['quantity']
        price = item['price']

        #product name
        if not product_name:
            return Response({
                    'message': 'incomplete product record: missing product_name'
                    },
                    status=status.HTTP_400_BAD_REQUEST)

        if not isinstance(product_name, str):
            return Response({
                    'message': 'invalid data type: product_name'
                    },
                    status=status.HTTP_400_BAD_REQUEST)
        #check product name exist in DB
        try:
            product = Product.objects.get(name=product_name)

        except Product.DoesNotExist:
            return Response({
                    'message': f'{product_name} does not exist'
                    },
                    status=status.HTTP_400_BAD_REQUEST)

        #check quantity
        if not quantity:
            return Response({
                    'message': 'incomplete product record: missing quantity'
                    },
                    status=status.HTTP_400_BAD_REQUEST)

        if not isinstance(quantity, int):
            return Response({
                    'message': 'invalid data type: quantity'
                    },
                    status=status.HTTP_400_BAD_REQUEST)

        if quantity <= 0:
            return Response({
                    'message': 'quantity less than or equal to 0'
                    },
                    status=status.HTTP_400_BAD_REQUEST)

        #check price
        if not price:
            return Response({
                    'message': 'incomplete product record: missing price'
                    },
                    status=status.HTTP_400_BAD_REQUEST)

        if not isinstance(price, int):
            return Response({
                    'message': 'invalid data type: price'
                    },
                    status=status.HTTP_400_BAD_REQUEST)

        if product.price != price:
            return Response({
                    'message':  f'invalid price of {product_name}'
                    },
                    status=status.HTTP_400_BAD_REQUEST)

        total_price += quantity * price
        product_items.append({
                'product_obj':product,
                'quantity': quantity
                })

    try:
        with transaction.atomic():

            order = Order(total_price=total_price, customer_name=customer_name)
            order.full_clean()
            order.save()

            order_item_models = []
            for item in product_items:
                order_item_models.append(OrderItem(order=order, product=item['product_obj'], quantity=item['quantity'], price=item['product_obj'].price))

            OrderItem.objects.bulk_create(order_item_models)

        return Response({
            'order_number': f'{order.order_number:08d}',
            'customer_name': order.customer_name,
            'total_price': order.total_price,
            'created_time': order.created_time.isoformat(),
            'message': 'order created success'
        }, status=status.HTTP_201_CREATED)

    except Exception as e:
        return Response({
                    'message': 'order creation failed'
                    },
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR)
