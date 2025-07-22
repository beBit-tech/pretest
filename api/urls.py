from django.contrib import admin
from django.urls import path
from api import views 

urlpatterns = [
    path('',views.sayhello),
    path('hello/<str:username>',views.greet),
    path('output-order/',views.output_order),
    path('import-order/',views.import_order),
    path('submit-form/',views.submit_form)]
