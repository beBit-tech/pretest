from django.http import HttpResponse,JsonResponse
from django.core import serializers
from rest_framework.decorators import api_view,renderer_classes,parser_classes
from rest_framework.renderers import JSONRenderer,TemplateHTMLRenderer
from rest_framework.response import Response
from rest_framework.parsers import JSONParser
from api.models import Order, PostForm, Inserted
import json,traceback

ACCEPTED_TOKEN = ('omni_pretest_token')


def key(n):
    return n.created_time 

def key2(n):
    return n.get('pk')


# @csrf_protect 在postman上必須加上cookie，才能通過
@api_view(['POST'])
@parser_classes([JSONParser])
@renderer_classes((JSONRenderer,TemplateHTMLRenderer))
def submit_form(request):
    if request.method == 'POST':
        try:
            if request.data.get('ACCEPTED_TOKEN') == ACCEPTED_TOKEN:
                p = PostForm(request.data)
                if p.is_valid(): #檢查是否合規，若有就取合規的值
                    order_number = p.cleaned_data.get('order_number')
                    total_price = p.cleaned_data.get('total_price')
                    o = Order.objects.filter(order_number = order_number).values()
                    if len(o) > 0:
                        res = {'msg':'Order Number is duplicated'}
                    else:
                        insert = Inserted(order_number,total_price) # 儲存值到DB
                        insert.saveValues()
                        res = {'data': {'order_number':order_number,
                                        'total_price':total_price}}
                else:
                    res = {'msg':'It\'s not a positive interger'}
            else:
                res = {'msg':'ACCEPTED_TOKEN is not right'}
        except:
            print(traceback.format_exc())
            print('!' * 30)
            res = {'msg': 'Server Error Occurs'}
        finally:
            return JsonResponse(res)

@api_view()
@renderer_classes((JSONRenderer,TemplateHTMLRenderer))
def import_order(request):
    res = Response({},template_name = 'import_order.html')
    res.set_cookie('ACCEPTED_TOKEN',ACCEPTED_TOKEN)
    return res

## response json format
@api_view()
def output_order(request):
    queryset = Order.objects.all()
    serial_data = serializers.serialize("json", queryset) # json string type
    data = json.loads(serial_data) 
    reversed_data = list(reversed(sorted(data, key = key2))) # must convert it into list type
    data = {'data': reversed_data}
    return Response(data)

@api_view()
def sayhello(request):
    return Response({"msg": "Hello World! This is from DRF"})

@api_view()
def greet(request,username):
    name = username.capitalize()
    return Response({"msg": f"Hi {name} ~ How are you doing today?"})


## response html format
# @api_view()
# @renderer_classes((JSONRenderer,TemplateHTMLRenderer))
# def output_order(request):
#     queryset = Order.objects.all()
#     print(queryset)
#     data = {'data': reversed(sorted(queryset, key = key))}
#     return Response(data, template_name = 'output_order.html')


# def sayhello(request):
#     return HttpResponse ("Hello Django !")

# def greet(request,username):
#     name = username.capitalize()
#     return HttpResponse(f"Hello {name} ! How's your day today?")