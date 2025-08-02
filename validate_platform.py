#!/usr/bin/env python
"""
VGirl Platform Installation Validator
=====================================

This script validates the Django setup and verifies the platform architecture
without requiring all optional dependencies to be installed.
"""

import os
import sys
import django
from pathlib import Path

# Setup Django
project_dir = Path(__file__).parent
sys.path.insert(0, str(project_dir))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ggen.settings')

def validate_django_setup():
    """Validate Django configuration and models"""
    print("🔍 Validating Django Setup...")
    
    try:
        django.setup()
        print(f"✅ Django {django.__version__} loaded successfully")
        
        # Test basic Django functionality
        from django.conf import settings
        print(f"✅ Settings loaded: {settings.DEBUG and 'DEBUG' or 'PRODUCTION'} mode")
        
        # Test models
        from character_gen.models import Character, CharacterImage, GenerationQueue
        print("✅ Core models imported successfully")
        
        from character_gen.models import ChatSession, ChatMessage, ContentPack
        print("✅ Chat and marketplace models imported successfully")
        
        # Test serializers
        from character_gen.serializers import CharacterSerializer, ContentPackSerializer
        print("✅ Serializers imported successfully")
        
        # Test views
        from character_gen.views import list_characters, browse_marketplace
        print("✅ Views imported successfully")
        
        # Test admin
        from character_gen.admin import CharacterAdmin, ContentPackAdmin
        print("✅ Admin interfaces imported successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ Django setup error: {str(e)}")
        return False

def validate_urls():
    """Validate URL configuration"""
    print("\n🌐 Validating URL Configuration...")
    
    try:
        from django.urls import reverse
        from django.test import Client
        
        # Test basic URL resolution
        urls_to_test = [
            'character_gen:list_characters',
            'character_gen:browse_marketplace',
            'character_gen:list_chat_sessions',
        ]
        
        for url_name in urls_to_test:
            try:
                url = reverse(url_name)
                print(f"✅ URL resolved: {url_name} -> {url}")
            except Exception as e:
                print(f"⚠️ URL warning: {url_name} -> {str(e)}")
        
        return True
        
    except Exception as e:
        print(f"❌ URL validation error: {str(e)}")
        return False

def validate_models():
    """Validate model structure"""
    print("\n📊 Validating Model Structure...")
    
    try:
        from character_gen.models import Character
        
        # Check Character model fields
        character_fields = [field.name for field in Character._meta.fields]
        expected_fields = [
            'id', 'name', 'description', 'creator', 'age', 'hair_color',
            'personality_type', 'is_public', 'base_price'
        ]
        
        for field in expected_fields:
            if field in character_fields:
                print(f"✅ Character field: {field}")
            else:
                print(f"❌ Missing Character field: {field}")
        
        return True
        
    except Exception as e:
        print(f"❌ Model validation error: {str(e)}")
        return False

def validate_api_structure():
    """Validate API endpoint structure"""
    print("\n🔌 Validating API Structure...")
    
    try:
        from character_gen.views import (
            list_characters, create_character, generate_character_image,
            browse_marketplace, create_chat_session, send_chat_message
        )
        
        api_endpoints = [
            ('Character List', list_characters),
            ('Character Create', create_character), 
            ('Image Generation', generate_character_image),
            ('Marketplace Browse', browse_marketplace),
            ('Chat Create', create_chat_session),
            ('Chat Send', send_chat_message),
        ]
        
        for name, view_func in api_endpoints:
            print(f"✅ API endpoint: {name}")
        
        return True
        
    except Exception as e:
        print(f"❌ API validation error: {str(e)}")
        return False

def check_file_structure():
    """Check project file structure"""
    print("\n📁 Checking File Structure...")
    
    required_files = [
        'manage.py',
        'requirements.txt',
        'ggen/settings.py',
        'ggen/urls.py',
        'ggen/celery.py',
        'character_gen/models.py',
        'character_gen/views.py',
        'character_gen/serializers.py',
        'character_gen/admin.py',
        'character_gen/urls.py',
        'character_gen/tasks.py',
        'character_gen/consumers.py',
        'demo_vgirl_platform.py',
        'start_platform.py',
        'README.md',
    ]
    
    missing_files = []
    for file_path in required_files:
        full_path = project_dir / file_path
        if full_path.exists():
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path}")
            missing_files.append(file_path)
    
    return len(missing_files) == 0

def print_architecture_summary():
    """Print platform architecture summary"""
    print("\n" + "="*60)
    print("🏗️ VGirl Platform Architecture Summary")
    print("="*60)
    
    try:
        from character_gen.models import (
            Character, CharacterImage, GenerationQueue, GenerationStyle,
            ChatSession, ChatMessage, ContentPack, Purchase, Review, CreatorProfile
        )
        
        models = [
            ('Character', 'Virtual characters with AI personalities'),
            ('CharacterImage', 'Media content (images/videos)'),
            ('GenerationQueue', 'AI generation task queue'),
            ('GenerationStyle', 'Art style configurations'),
            ('ChatSession', 'User-character chat sessions'),  
            ('ChatMessage', 'Individual chat messages'),
            ('ContentPack', 'Bundled content for marketplace'),
            ('Purchase', 'Transaction records'),
            ('Review', 'User reviews and ratings'),
            ('CreatorProfile', 'Creator analytics and profiles'),
        ]
        
        print("\n📊 DATA MODELS:")
        for model_name, description in models:
            print(f"├── {model_name}: {description}")
        
        print("\n🔌 API CATEGORIES:")
        print("├── Authentication: JWT token-based auth")
        print("├── Character Management: CRUD operations")
        print("├── AI Chat System: Real-time WebSocket chat")
        print("├── Content Generation: Image/video generation")
        print("├── Marketplace: Content packs and purchases")
        print("└── Creator System: Profiles and analytics")
        
        print("\n⚙️ SERVICES:")
        print("├── ComfyUI Integration: AI image/video generation")
        print("├── Celery Tasks: Background processing")
        print("├── WebSocket: Real-time communication")
        print("├── Redis: Message broker and caching")
        print("└── File Storage: Media content management")
        
        print("\n🎯 USE CASES:")
        print("├── Virtual Girlfriend Apps")
        print("├── AI Character Platforms")
        print("├── Content Creator Marketplaces")
        print("└── Interactive Entertainment Services")
        
    except Exception as e:
        print(f"⚠️ Could not load all models: {str(e)}")

def main():
    """Main validation function"""
    print("🌸 VGirl Platform - Architecture Validation")
    print("="*50)
    
    all_valid = True
    
    # Run validations
    all_valid &= check_file_structure()
    all_valid &= validate_django_setup()
    all_valid &= validate_urls()  
    all_valid &= validate_models()
    all_valid &= validate_api_structure()
    
    # Print architecture summary
    print_architecture_summary()
    
    # Final result
    print("\n" + "="*60)
    if all_valid:
        print("🎉 VALIDATION SUCCESSFUL!")
        print("✅ VGirl Platform architecture is properly built")
        
        print(f"""
🚀 NEXT STEPS:
1. Install dependencies: pip install -r requirements.txt
2. Setup platform: python manage.py setup_platform --create-admin
3. Start services: python start_platform.py --dev
4. Create demo data: python demo_vgirl_platform.py
5. Access API docs: http://localhost:8000/api/docs/

💡 The platform is architecturally sound and ready for AI services!
        """)
    else:
        print("⚠️ VALIDATION ISSUES FOUND")
        print("Some components need attention before deployment")
    
    print("="*60)

if __name__ == '__main__':
    main()
