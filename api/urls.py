from django.contrib import admin
from django.urls import path
from api.views import import_order

urlpatterns = [
    path("orders/", import_order, name = "import_order")
]