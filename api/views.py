from django.db import transaction
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from rest_framework.reverse import reverse
from .models import Order, Product, OrderItem
from .decorators import validate_token
from .serializers import OrderSerializer, OrderListSerializer, ProductSerializer

VALID_ORDER_STATUSES = frozenset(choice[0] for choice in Order.STATUS_CHOICES)


@api_view(['GET'])
def api_root(request):
    """
    API 測試頁 - 列出所有可用的端點
    """
    return Response({
        'products': reverse('products', request=request),
        'orders': reverse('orders', request=request),
        'import-order': reverse('import-order', request=request),
    })


@api_view(['POST'])
@validate_token
def import_order(request):
    order_number = request.data.get('order_number')
    total_price = request.data.get('total_price')

    if not order_number or total_price is None:
        return Response(
            {'error': 'Missing required fields'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        total_price = int(total_price)
        if total_price < 0:
            return Response(
                {'error': 'Invalid total_price'},
                status=status.HTTP_400_BAD_REQUEST
            )
    except (ValueError, TypeError):
        return Response(
            {'error': 'Invalid total_price'},
            status=status.HTTP_400_BAD_REQUEST
        )

    if Order.objects.filter(order_number=order_number).exists():
        return Response(
            {'error': 'Duplicate order number'},
            status=status.HTTP_400_BAD_REQUEST
        )

    customer_name = request.data.get('customer_name', '')
    customer_email = request.data.get('customer_email', '')
    items = request.data.get('products', [])

    # Merge duplicate products
    products = {}
    for idx, item in enumerate(items):
        pid = item.get('product_id')
        if pid is None:
            return Response(
                {'error': f'Missing product_id at index {idx}'},
                status=status.HTTP_400_BAD_REQUEST
            )

        qty = item.get('quantity', 1)
        try:
            qty = int(qty)
            if qty <= 0:
                return Response(
                    {'error': f'Invalid quantity at index {idx}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        except (ValueError, TypeError):
            return Response(
                {'error': f'Invalid quantity at index {idx}'},
                status=status.HTTP_400_BAD_REQUEST
            )

        products[pid] = products.get(pid, 0) + qty

    product_objs = Product.objects.in_bulk(products.keys())

    missing = products.keys() - product_objs.keys()
    if missing:
        return Response(
            {'error': f'Products not found: {sorted(missing)}'},
            status=status.HTTP_404_NOT_FOUND
        )

    with transaction.atomic():
        order = Order.objects.create(
            order_number=order_number,
            total_price=total_price,
            customer_name=customer_name,
            customer_email=customer_email
        )

        items = []
        for pid, qty in products.items():
            p = product_objs[pid]
            items.append(OrderItem(
                order=order,
                product=p,
                quantity=qty,
                price_at_purchase=p.price
            ))
        OrderItem.objects.bulk_create(items)

    order = Order.objects.prefetch_related('items__product').get(id=order.id)
    return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
def list_orders(request):
    orders = Order.objects.all()

    status_filter = request.GET.get('status')
    if status_filter:
        if status_filter not in VALID_ORDER_STATUSES:
            return Response(
                {'error': f'Invalid status: {status_filter}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        orders = orders.filter(status=status_filter)

    paginator = PageNumberPagination()
    page = paginator.paginate_queryset(orders, request)
    return paginator.get_paginated_response(
        OrderListSerializer(page, many=True).data
    )


@api_view(['GET'])
def get_order_detail(request, order_number):
    try:
        order = Order.objects.prefetch_related('items__product').get(
            order_number=order_number
        )
        return Response(OrderSerializer(order).data)
    except Order.DoesNotExist:
        return Response(
            {'error': 'Order not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
def list_products(request):
    paginator = PageNumberPagination()
    page = paginator.paginate_queryset(Product.objects.all(), request)
    return paginator.get_paginated_response(
        ProductSerializer(page, many=True).data
    )