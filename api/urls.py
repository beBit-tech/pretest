from django.contrib import admin
from django.urls import path
from api.views import import_order, import_product, buy_product

urlpatterns = [
    path('import-order/', import_order),
    path('import-product/', import_product),
    path('buy-product/', buy_product)
]