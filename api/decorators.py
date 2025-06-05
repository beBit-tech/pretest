from rest_framework.response import Response
from functools import wraps

ACCEPTED_TOKEN = ('omni_pretest_token')

def token_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        token = request.data.get('token')
        if token not in ACCEPTED_TOKEN:
            return Response({'error': 'Invalid token'}, status=401)
        return view_func(request, *args, **kwargs)
    return _wrapped_view
