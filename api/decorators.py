from functools import wraps
from rest_framework.response import Response
from rest_framework import status

ACCEPTED_TOKEN = 'omni_pretest_token'


def validate_token(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        token = request.data.get('token')

        if not token:
            return Response(
                {'error': 'Token is required'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        if token != ACCEPTED_TOKEN:
            return Response(
                {'error': 'Invalid token'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        return view_func(request, *args, **kwargs)

    return wrapper
