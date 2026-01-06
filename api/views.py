from rest_framework.decorators import api_view
from rest_framework.response import Response
from .decorator import require_api_token
from .models import Order
from django.db import IntegrityError


@api_view(['POST'])
@require_api_token
def import_order(request):

    order_number = request.data.get("order_number")
    total_price = request.data.get("total_price")

    if not order_number or not total_price:
        return Response({"message":"Missing fields"}, status= 400)
    
    try:
        total_price = float(total_price)
    except:
        return Response({"message":"total_price must be numeric"}, status=400)
    
    try:
        order = Order.objects.create(order_number=order_number, total_price=total_price)

    except IntegrityError:
        return Response({"message":"Order already exists"},status= 400)
    
    except Exception :
        return Response({"message":"Create failed"}, status= 400)
    

    return Response(
        {"message":"success", 
         "order_id":order.id, 
         "order_number":order_number
         },
         status= 201
    )
