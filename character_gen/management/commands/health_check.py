from django.core.management.base import BaseCommand
from django.conf import settings
import requests
import redis
import json
from datetime import datetime

from character_gen.models import ComfyUIServer, GenerationQueue, Character


class Command(BaseCommand):
    help = 'Check health status of all AI services and platform components'

    def add_arguments(self, parser):
        parser.add_argument(
            '--fix',
            action='store_true',
            help='Attempt to fix issues where possible',
        )

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('🔍 VGirl Platform Health Check')
        )
        self.stdout.write('='*50)
        
        all_healthy = True
        
        # Check database
        db_healthy = self.check_database()
        all_healthy = all_healthy and db_healthy
        
        # Check Redis
        redis_healthy = self.check_redis()
        all_healthy = all_healthy and redis_healthy
        
        # Check ComfyUI servers
        comfyui_healthy = self.check_comfyui_servers(options.get('fix', False))
        all_healthy = all_healthy and comfyui_healthy
        
        # Check generation queue
        queue_healthy = self.check_generation_queue()
        all_healthy = all_healthy and queue_healthy
        
        # Check file storage
        storage_healthy = self.check_file_storage()
        all_healthy = all_healthy and storage_healthy
        
        # Print summary
        self.print_health_summary(all_healthy)

    def check_database(self):
        """Check database connectivity and models"""
        self.stdout.write('\n📊 Checking Database...')
        
        try:
            # Test basic database operations
            user_count = Character.objects.count()
            queue_count = GenerationQueue.objects.count()
            
            self.stdout.write(f'  ✅ Database connection: OK')
            self.stdout.write(f'  ✅ Characters in database: {user_count}')
            self.stdout.write(f'  ✅ Queue items: {queue_count}')
            
            return True
            
        except Exception as e:
            self.stdout.write(f'  ❌ Database error: {str(e)}')
            return False

    def check_redis(self):
        """Check Redis connectivity"""
        self.stdout.write('\n🔴 Checking Redis...')
        
        try:
            # Parse Redis URL from settings
            redis_url = getattr(settings, 'CELERY_BROKER_URL', 'redis://localhost:6379/0')
            
            # Connect to Redis
            r = redis.from_url(redis_url)
            r.ping()
            
            # Test set/get
            test_key = 'vgirl_health_check'
            r.set(test_key, 'ok')
            result = r.get(test_key)
            r.delete(test_key)
            
            if result == b'ok':
                self.stdout.write(f'  ✅ Redis connection: OK')
                self.stdout.write(f'  ✅ Redis read/write: OK')
                return True
            else:
                self.stdout.write(f'  ❌ Redis read/write test failed')
                return False
                
        except Exception as e:
            self.stdout.write(f'  ❌ Redis error: {str(e)}')
            self.stdout.write(f'  💡 Make sure Redis is running: redis-server')
            return False

    def check_comfyui_servers(self, fix=False):
        """Check ComfyUI server status"""
        self.stdout.write('\n⚙️ Checking ComfyUI Servers...')
        
        servers = ComfyUIServer.objects.all()
        if not servers.exists():
            self.stdout.write('  ⚠️ No ComfyUI servers configured')
            return False
        
        all_servers_ok = True
        
        for server in servers:
            try:
                # Test server connection
                response = requests.get(f'{server.url}/system_stats', timeout=10)
                
                if response.status_code == 200:
                    stats = response.json()
                    
                    self.stdout.write(f'  ✅ {server.name}: Online')
                    self.stdout.write(f'    - URL: {server.url}')
                    self.stdout.write(f'    - System: {stats.get("system", {}).get("os", "Unknown")}')
                    
                    # Update server status if fix mode
                    if fix:
                        server.is_online = True
                        server.last_ping = datetime.now()
                        server.save()
                        
                else:
                    self.stdout.write(f'  ❌ {server.name}: HTTP {response.status_code}')
                    all_servers_ok = False
                    
            except requests.exceptions.ConnectionError:
                self.stdout.write(f'  ❌ {server.name}: Connection refused ({server.url})')
                self.stdout.write(f'    💡 Make sure ComfyUI is running at {server.url}')
                all_servers_ok = False
                
                if fix:
                    server.is_online = False
                    server.save()
                    
            except Exception as e:
                self.stdout.write(f'  ❌ {server.name}: {str(e)}')
                all_servers_ok = False
        
        return all_servers_ok

    def check_generation_queue(self):
        """Check generation queue status"""
        self.stdout.write('\n⏳ Checking Generation Queue...')
        
        try:
            pending_count = GenerationQueue.objects.filter(status='pending').count()
            processing_count = GenerationQueue.objects.filter(status='processing').count()
            failed_count = GenerationQueue.objects.filter(status='failed').count()
            completed_count = GenerationQueue.objects.filter(status='completed').count()
            
            self.stdout.write(f'  ✅ Queue status check: OK')
            self.stdout.write(f'    - Pending: {pending_count}')
            self.stdout.write(f'    - Processing: {processing_count}')
            self.stdout.write(f'    - Failed: {failed_count}')
            self.stdout.write(f'    - Completed: {completed_count}')
            
            # Check for stuck items
            from django.utils import timezone
            from datetime import timedelta
            
            stuck_items = GenerationQueue.objects.filter(
                status='processing',
                updated_at__lt=timezone.now() - timedelta(hours=1)
            )
            
            if stuck_items.exists():
                self.stdout.write(f'  ⚠️ Found {stuck_items.count()} potentially stuck items')
                return False
                
            return True
            
        except Exception as e:
            self.stdout.write(f'  ❌ Queue check error: {str(e)}')
            return False

    def check_file_storage(self):
        """Check file storage directories and permissions"""
        self.stdout.write('\n📁 Checking File Storage...')
        
        try:
            import os
            
            # Check media directory
            media_root = getattr(settings, 'MEDIA_ROOT', None)
            if media_root and os.path.exists(media_root):
                self.stdout.write(f'  ✅ Media directory exists: {media_root}')
                
                # Check write permissions
                test_file = os.path.join(media_root, 'health_check.txt')
                try:
                    with open(test_file, 'w') as f:
                        f.write('test')
                    os.remove(test_file)
                    self.stdout.write(f'  ✅ Media directory writable: OK')
                except:
                    self.stdout.write(f'  ❌ Media directory not writable')
                    return False
                    
            else:
                self.stdout.write(f'  ❌ Media directory not found: {media_root}')
                return False
            
            # Check static directory
            static_root = getattr(settings, 'STATIC_ROOT', None)
            if static_root:
                self.stdout.write(f'  ✅ Static root configured: {static_root}')
            
            return True
            
        except Exception as e:
            self.stdout.write(f'  ❌ File storage error: {str(e)}')
            return False

    def print_health_summary(self, all_healthy):
        """Print overall health summary"""
        self.stdout.write('\n' + '='*50)
        
        if all_healthy:
            self.stdout.write(
                self.style.SUCCESS('🎉 All Systems Healthy!')
            )
            self.stdout.write(
                'Your VGirl Platform is ready for AI character generation!'
            )
        else:
            self.stdout.write(
                self.style.ERROR('⚠️ Some Issues Found')
            )
            self.stdout.write(
                'Please address the issues above before using the platform.'
            )
        
        self.stdout.write('\n💡 Quick Start Commands:')
        self.stdout.write('  • Start Redis: redis-server')
        self.stdout.write('  • Start Celery: celery -A ggen worker -l info')
        self.stdout.write('  • Start Django: python manage.py runserver')
        self.stdout.write('  • Health check: python manage.py health_check')
        self.stdout.write('  • Demo data: python demo_vgirl_platform.py')
        
        self.stdout.write('='*50)
