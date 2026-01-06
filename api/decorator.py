from rest_framework.response import Response
from functools import wraps

ACCEPTED_TOKEN = ('omni_pretest_token')

def require_api_token(view):

    @wraps(view)
    def check_token(request, *args, **kwargs):

        token = request.data.get("access_token")

        if token != ACCEPTED_TOKEN:
            return Response(
                {"message": "Invalid token"},
                status=401
            )
        
        return view(request, *args, **kwargs)

    return check_token