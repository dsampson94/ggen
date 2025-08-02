#!/usr/bin/env python
"""
VGirl Platform Startup Script
============================

This script sets up and starts the complete VGirl platform with all AI services.
Run this script to get the platform running with all dependencies.

Usage:
    python start_platform.py [--dev] [--production]
"""

import os
import sys
import subprocess
import time
import requests
from pathlib import Path

# Add the project directory to Python path
project_dir = Path(__file__).parent
sys.path.insert(0, str(project_dir))

# Set Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ggen.settings')

import django
django.setup()

from django.core.management import execute_from_command_line
from django.conf import settings


class PlatformStarter:
    def __init__(self, dev_mode=True):
        self.dev_mode = dev_mode
        self.processes = []
        
    def print_banner(self):
        """Print startup banner"""
        print("""
🌸 =============================================== 🌸
   VGirl Platform - AI Character Generation
   Starting Up All Services...
🌸 =============================================== 🌸
        """)
    
    def check_prerequisites(self):
        """Check if all prerequisites are installed"""
        print("🔍 Checking Prerequisites...")
        
        # Check Python packages
        required_packages = [
            'django', 'djangorestframework', 'celery', 
            'redis', 'channels', 'pillow'
        ]
        
        missing_packages = []
        for package in required_packages:
            try:
                __import__(package)
                print(f"  ✅ {package}")
            except ImportError:
                missing_packages.append(package)
                print(f"  ❌ {package} - NOT INSTALLED")
        
        if missing_packages:
            print(f"\n❌ Missing packages: {', '.join(missing_packages)}")
            print("Install with: pip install -r requirements.txt")
            return False
        
        # Check Redis
        try:
            import redis
            r = redis.Redis(host='localhost', port=6379, db=0)
            r.ping()
            print("  ✅ Redis server")
        except:
            print("  ❌ Redis server - NOT RUNNING")
            print("  💡 Start Redis: redis-server")
            return False
        
        print("✅ All prerequisites satisfied!")
        return True
    
    def setup_database(self):
        """Set up database with migrations"""
        print("\n📊 Setting up Database...")
        
        try:
            # Run migrations
            execute_from_command_line(['manage.py', 'migrate'])
            print("✅ Database migrations completed")
            
            # Set up platform data
            execute_from_command_line(['manage.py', 'setup_platform', '--create-admin'])
            print("✅ Platform setup completed")
            
            return True
            
        except Exception as e:
            print(f"❌ Database setup failed: {str(e)}")
            return False
    
    def start_celery_worker(self):
        """Start Celery worker in background"""
        print("\n⚙️ Starting Celery Worker...")
        
        try:
            if self.dev_mode:
                # Development mode - start in background
                celery_cmd = [
                    sys.executable, '-m', 'celery', 
                    '-A', 'ggen', 'worker', 
                    '-l', 'info',
                    '--concurrency=2'
                ]
            else:
                # Production mode
                celery_cmd = [
                    sys.executable, '-m', 'celery',
                    '-A', 'ggen', 'worker',
                    '-l', 'info',
                    '--concurrency=4',
                    '--max-tasks-per-child=1000'
                ]
            
            process = subprocess.Popen(
                celery_cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            self.processes.append(('celery-worker', process))
            time.sleep(3)  # Give it time to start
            
            if process.poll() is None:
                print("✅ Celery worker started successfully")
                return True
            else:
                print("❌ Celery worker failed to start")
                return False
                
        except Exception as e:
            print(f"❌ Failed to start Celery worker: {str(e)}")
            return False
    
    def start_celery_beat(self):
        """Start Celery beat scheduler"""
        print("\n⏰ Starting Celery Beat Scheduler...")
        
        try:
            beat_cmd = [
                sys.executable, '-m', 'celery',
                '-A', 'ggen', 'beat',
                '-l', 'info'
            ]
            
            process = subprocess.Popen(
                beat_cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            self.processes.append(('celery-beat', process))
            time.sleep(2)
            
            if process.poll() is None:
                print("✅ Celery beat scheduler started")
                return True
            else:
                print("❌ Celery beat scheduler failed to start")
                return False
                
        except Exception as e:
            print(f"❌ Failed to start Celery beat: {str(e)}")
            return False
    
    def check_comfyui_server(self):
        """Check if ComfyUI server is running"""
        print("\n⚙️ Checking ComfyUI Server...")
        
        try:
            response = requests.get('http://localhost:8188/system_stats', timeout=5)
            if response.status_code == 200:
                print("✅ ComfyUI server is running")
                return True
            else:
                print("⚠️ ComfyUI server responding with errors")
                return False
                
        except requests.exceptions.ConnectionError:
            print("⚠️ ComfyUI server not running (optional)")
            print("  💡 Start ComfyUI manually if you need AI generation")
            return True  # Not critical for basic operation
            
        except Exception as e:
            print(f"⚠️ ComfyUI server check failed: {str(e)}")
            return True  # Not critical
    
    def start_django_server(self):
        """Start Django development server"""
        print(f"\n🚀 Starting Django Server...")
        
        try:
            if self.dev_mode:
                server_cmd = [
                    sys.executable, 'manage.py', 'runserver', 
                    '0.0.0.0:8000'
                ]
            else:
                # Production would use gunicorn
                server_cmd = [
                    'gunicorn', 'ggen.wsgi:application',
                    '--bind', '0.0.0.0:8000',
                    '--workers', '3'
                ]
            
            print("✅ Django server starting...")
            print("🌐 API Documentation: http://localhost:8000/api/docs/")
            print("⚡ Admin Panel: http://localhost:8000/admin/")
            
            # Run server in foreground (this blocks)
            subprocess.run(server_cmd)
            
        except KeyboardInterrupt:
            print("\n🛑 Shutting down Django server...")
        except Exception as e:
            print(f"❌ Failed to start Django server: {str(e)}")
    
    def cleanup_processes(self):
        """Clean up background processes"""
        print("\n🧹 Cleaning up background processes...")
        
        for name, process in self.processes:
            try:
                process.terminate()
                process.wait(timeout=5)
                print(f"✅ Stopped {name}")
            except:
                try:
                    process.kill()
                    print(f"✅ Force stopped {name}")
                except:
                    print(f"⚠️ Could not stop {name}")
    
    def start_platform(self):
        """Start the complete platform"""
        self.print_banner()
        
        # Check prerequisites
        if not self.check_prerequisites():
            return False
        
        # Set up database
        if not self.setup_database():
            return False
        
        # Start background services
        if not self.start_celery_worker():
            return False
        
        if not self.start_celery_beat():
            return False
        
        # Check optional services
        self.check_comfyui_server()
        
        # Print startup summary
        self.print_startup_summary()
        
        try:
            # Start Django server (blocks until Ctrl+C)
            self.start_django_server()
        finally:
            # Clean up when shutting down
            self.cleanup_processes()
        
        return True
    
    def print_startup_summary(self):
        """Print startup summary"""
        print(f"""
🎉 ============================================== 🎉
   VGirl Platform Successfully Started!
🎉 ============================================== 🎉

🌐 API Endpoints:
   • API Documentation: http://localhost:8000/api/docs/
   • Admin Panel: http://localhost:8000/admin/
   • Character API: http://localhost:8000/api/characters/
   • Marketplace API: http://localhost:8000/api/marketplace/
   • Chat API: http://localhost:8000/api/chat/

⚡ WebSocket Endpoints:
   • Chat: ws://localhost:8000/ws/chat/<session_id>/
   • Generation Progress: ws://localhost:8000/ws/character_gen/

🔧 Background Services:
   • ✅ Celery Worker (AI generation tasks)
   • ✅ Celery Beat (scheduled tasks)
   • ✅ Redis (message broker)

📚 Quick Commands:
   • Health Check: python manage.py health_check
   • Demo Data: python demo_vgirl_platform.py
   • Create User: python manage.py createsuperuser

💡 Admin Login:
   • Username: admin
   • Password: admin123
   • Email: admin@example.com

🌸 Ready for AI-powered virtual character generation!

Press Ctrl+C to stop all services.
        """)


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Start VGirl Platform')
    parser.add_argument('--dev', action='store_true', help='Development mode')
    parser.add_argument('--production', action='store_true', help='Production mode')
    
    args = parser.parse_args()
    
    # Determine mode
    dev_mode = not args.production
    
    # Start platform
    starter = PlatformStarter(dev_mode=dev_mode)
    success = starter.start_platform()
    
    if success:
        print("✅ Platform started successfully!")
    else:
        print("❌ Platform startup failed!")
        sys.exit(1)


if __name__ == '__main__':
    main()
