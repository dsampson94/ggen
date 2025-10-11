"""Health check views for production deployment"""
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views import View
from django.db import connection
import json

@method_decorator(csrf_exempt, name='dispatch')
class HealthCheckView(View):
    """Health check endpoint for load balancers"""
    
    def get(self, request):
        """Basic health check"""
        try:
            # Check database connection
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
            
            return JsonResponse({
                'status': 'healthy',
                'service': 'GGen API',
                'version': '1.0.0',
                'database': 'connected'
            })
        except Exception as e:
            return JsonResponse({
                'status': 'unhealthy',
                'error': str(e)
            }, status=503)
    
    def post(self, request):
        """Detailed health check"""
        health_data = {
            'status': 'healthy',
            'service': 'GGen API',
            'checks': {}
        }
        
        # Database check
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) FROM django_migrations")
                count = cursor.fetchone()[0]
            health_data['checks']['database'] = {'status': 'healthy', 'migrations': count}
        except Exception as e:
            health_data['checks']['database'] = {'status': 'unhealthy', 'error': str(e)}
            health_data['status'] = 'degraded'
        
        # Import check
        try:
            from character_gen.models import Character
            character_count = Character.objects.count()
            health_data['checks']['models'] = {'status': 'healthy', 'characters': character_count}
        except Exception as e:
            health_data['checks']['models'] = {'status': 'unhealthy', 'error': str(e)}
            health_data['status'] = 'degraded'
        
        status_code = 200 if health_data['status'] == 'healthy' else 503
        return JsonResponse(health_data, status=status_code)