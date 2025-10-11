"""
Simple root views for the API
"""
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def api_root(request):
    """Simple API root endpoint"""
    return JsonResponse({
        'message': 'GGen API - AI Character Generation',
        'version': '1.0.0',
        'status': 'online',
        'endpoints': {
            'health': '/health/',
            'admin': '/admin/',
            'api_docs': '/api/schema/swagger-ui/',
            'characters': '/api/characters/',
            'auth': '/api/token/',
        }
    })
