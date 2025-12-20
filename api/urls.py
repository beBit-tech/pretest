from django.urls import path
from api.views import api_root, import_order, list_orders, get_order_detail, list_products

urlpatterns = [
    path('', api_root, name='api-root'),
    path('import-order/', import_order, name='import-order'),
    path('orders/', list_orders, name='orders'),
    path('orders/<str:order_number>/', get_order_detail, name='order-detail'),
    path('products/', list_products, name='products'),
]