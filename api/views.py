from api.models import Order, Product
from rest_framework.decorators import api_view
from rest_framework.response import Response
from api.decorators import token_required
# Create your views here.

ACCEPTED_TOKEN = ('omni_pretest_token',)

@api_view(['POST'])
@token_required
def import_order(request):
    order_number = request.data.get('order_number')
    total_price = request.data.get('total_price')
    products_data = request.data.get('products', [])

    if not order_number or not total_price:
        return Response({'error': 'Missing order_number or total_price'}, status=400)

    try:
        order, created = Order.objects.get_or_create(
            order_number=order_number,
            defaults={'total_price': total_price}
        )
        if not created:
            return Response({'error': 'Order with this order_number already exists.'}, status=400)

        # 建立產品並與訂單關聯
        for prod in products_data:
            product, _ = Product.objects.get_or_create(
                name=prod.get('name'),
                defaults={'price': prod.get('price')}
            )
            order.products.add(product)

        order.save()

    except Exception as e:
        return Response({'error': str(e)}, status=400)

    return Response({
        'message': 'Order and products created',
        'order_id': order.id
    }, status=201)