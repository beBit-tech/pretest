from django.shortcuts import render
from django.http import HttpResponseBadRequest
from rest_framework.decorators import api_view
from rest_framework.response import Response  # 使用 DRF Response
from rest_framework import status
from .models import Order
from functools import wraps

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
        amount = request.data.get('amount')
        order = Order(total_price=amount) #創建物件但不儲存
        order.full_clean() #顯示觸發模型驗證
        order.save()
        return Response({
            'status': 'success',
            'order_number': f'{order.order_number:08d}',
            'total_price': order.total_price,
            'created_time': order.created_time.isoformat(),
            'message': 'order created success'
        }, status=status.HTTP_200_OK)
    except Exception as e:
    	return Response({
            'status': 'error',
            'message': str(e)
        }, status=status.HTTP_400_BAD_REQUEST)