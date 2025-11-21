import json
from django.http import JsonResponse
from functools import wraps
from django.conf import settings

def check_token(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):        
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        
        if not auth_header.startswith('Bearer '):
            return JsonResponse({"error": "Missing or invalid token format"}, status=401)

        try:
            token = auth_header.split(' ')[1]
        except IndexError:
            return JsonResponse({"error": "Token missing"}, status=401)
        
        if token != getattr(settings, 'API_AUTH_TOKEN', None):
            return JsonResponse({"error": "Invalid access token"}, status=401)
            
        return view_func(request, *args, **kwargs)
        
    return _wrapped_view