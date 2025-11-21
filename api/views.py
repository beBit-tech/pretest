import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db import transaction
from django.utils import timezone
from .models import Order, Product
from .decorators import check_token

@csrf_exempt
@check_token
def import_order(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            
            order_ref = data.get('id')
            price = data.get('price')
            products_data = data.get('products', [])

            if not order_ref or price is None:
                return JsonResponse({'error': 'Missing required fields (id, price)'}, status=400)

            now = timezone.now()

            with transaction.atomic():
                order = Order.objects.filter(order_number=order_ref).first()
                
                if order:
                    order.total_price = price
                    order.updated_time = now
                    order.save()
                    created = False
                else:
                    order = Order.objects.create(
                        order_number=order_ref,
                        total_price=price,
                        created_time=now,
                        updated_time=now
                    )
                    created = True

                products_to_add = []
                
                for prod_data in products_data:
                    p_name = prod_data.get('name')
                    p_price = prod_data.get('price')
                    
                    if p_name and p_price is not None:
                        product, _ = Product.objects.get_or_create(
                            name=p_name,
                            defaults={'price': p_price}
                        )
                        products_to_add.append(product)
                
                if products_to_add:
                    order.products.set(products_to_add)

            status_msg = 'created' if created else 'updated'
            return JsonResponse({'message': f'Order {status_msg} successfully'}, status=200)

        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    return JsonResponse({'error': 'Method not allowed'}, status=405)



