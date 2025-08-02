#!/usr/bin/env python
"""
Local Development Setup Script for GGen
Run this to set up the project for local development without external dependencies.
"""

import os
import sys
import subprocess
import django
from pathlib import Path

# Add the project directory to Python path
project_dir = Path(__file__).resolve().parent
sys.path.append(str(project_dir))

# Set Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ggen.settings')

def run_command(command, description):
    """Run a command and print status"""
    print(f"\n{'='*50}")
    print(f"🚀 {description}")
    print(f"{'='*50}")
    
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ Success: {description}")
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error: {description}")
        print(f"Error output: {e.stderr}")
        return False

def setup_django():
    """Setup Django environment"""
    django.setup()
    
    # Import here after Django is set up
    from django.core.management import execute_from_command_line
    from django.contrib.auth.models import User
    
    print("\n" + "="*50)
    print("🔧 Setting up Django database...")
    print("="*50)
    
    try:
        # Make migrations
        execute_from_command_line(['manage.py', 'makemigrations'])
        print("✅ Created migrations")
        
        # Apply migrations
        execute_from_command_line(['manage.py', 'migrate'])
        print("✅ Applied migrations")
        
        # Setup initial data
        execute_from_command_line(['manage.py', 'setup_initial_data'])
        print("✅ Setup initial data")
        
        # Check if superuser exists
        if not User.objects.filter(is_superuser=True).exists():
            print("\n📝 Creating superuser account...")
            print("Please enter details for the admin account:")
            execute_from_command_line(['manage.py', 'createsuperuser'])
        else:
            print("✅ Superuser already exists")
            
        return True
        
    except Exception as e:
        print(f"❌ Django setup error: {str(e)}")
        return False

def create_local_settings():
    """Create local development settings"""
    local_settings = """
# Local development settings
# This file is ignored by git

DEBUG = True
ALLOWED_HOSTS = ['localhost', '127.0.0.1']

# Disable external dependencies for local development
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels.layers.InMemoryChannelLayer',
    },
}

# Disable Redis/Celery for local development
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True

# Use local file storage
DEFAULT_FILE_STORAGE = 'django.core.files.storage.FileSystemStorage'

# Disable external services
USE_EXTERNAL_SERVICES = False

print("🔧 Local development mode enabled")
print("📁 Using SQLite database")
print("💾 Using local file storage")
print("🚫 External services disabled")
"""
    
    local_settings_path = project_dir / 'ggen' / 'local_settings.py'
    if not local_settings_path.exists():
        with open(local_settings_path, 'w') as f:
            f.write(local_settings)
        print(f"✅ Created local_settings.py")
    else:
        print("✅ local_settings.py already exists")

def main():
    """Main setup function"""
    print("🎯 GGen Local Development Setup")
    print("================================")
    print("Setting up your character generation API for local development...")
    print("This will create a local SQLite database and set up mock services.")
    
    # Create necessary directories
    dirs_to_create = [
        'media',
        'media/character_images',
        'static',
        'logs'
    ]
    
    for dir_name in dirs_to_create:
        dir_path = project_dir / dir_name
        dir_path.mkdir(exist_ok=True)
        print(f"📁 Created directory: {dir_name}")
    
    # Create local settings
    create_local_settings()
    
    # Setup Django
    if setup_django():
        print("\n" + "="*50)
        print("🎉 LOCAL SETUP COMPLETE!")
        print("="*50)
        print("\n📋 Next Steps:")
        print("1. Start development server: python manage.py runserver")
        print("2. Visit API docs: http://localhost:8000/")
        print("3. Access admin: http://localhost:8000/admin/")
        print("4. Test API endpoints with the interactive documentation")
        print("\n💡 Notes:")
        print("- Generation requests will be queued but won't process without ComfyUI")
        print("- All API endpoints are functional for testing")
        print("- WebSocket connections work for real-time updates")
        print("- Images are stored locally in media/character_images/")
        print("\n🚀 Ready for development!")
    else:
        print("\n❌ Setup failed. Please check the errors above.")

if __name__ == '__main__':
    main()
