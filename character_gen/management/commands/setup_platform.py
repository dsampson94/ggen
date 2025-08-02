from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from decimal import Decimal
import os

from character_gen.models import (
    GenerationStyle, ComfyUIServer, VideoSettings,
    Character, CharacterImage, ContentPack, CreatorProfile
)


class Command(BaseCommand):
    help = 'Set up VGirl Platform with initial data and configurations'

    def add_arguments(self, parser):
        parser.add_argument(
            '--create-admin',
            action='store_true',
            help='Create admin user',
        )
        parser.add_argument(
            '--admin-username',
            type=str,
            default='admin',
            help='Admin username (default: admin)',
        )
        parser.add_argument(
            '--admin-email',
            type=str,
            default='admin@example.com',
            help='Admin email (default: admin@example.com)',
        )
        parser.add_argument(
            '--admin-password',
            type=str,
            default='admin123',
            help='Admin password (default: admin123)',
        )

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('🚀 Setting up VGirl Platform...')
        )

        # Create necessary directories
        self.create_directories()
        
        # Set up generation styles
        self.setup_generation_styles()
        
        # Set up ComfyUI servers
        self.setup_comfyui_servers()
        
        # Set up video settings
        self.setup_video_settings()
        
        # Create admin user if requested
        if options['create_admin']:
            self.create_admin_user(
                options['admin_username'],
                options['admin_email'],
                options['admin_password']
            )
        
        self.stdout.write(
            self.style.SUCCESS('✅ VGirl Platform setup complete!')
        )
        
        self.print_summary()

    def create_directories(self):
        """Create necessary directories for media storage"""
        self.stdout.write('📁 Creating directories...')
        
        directories = [
            'media',
            'media/characters',
            'media/character_images',
            'media/character_videos',
            'media/creator_avatars',
            'static',
            'logs',
        ]
        
        from django.conf import settings
        base_dir = settings.BASE_DIR
        
        for directory in directories:
            dir_path = base_dir / directory
            dir_path.mkdir(parents=True, exist_ok=True)
            self.stdout.write(f'  ✓ Created {directory}/')

    def setup_generation_styles(self):
        """Set up default generation styles"""
        self.stdout.write('🎨 Setting up generation styles...')
        
        styles = [
            {
                'name': 'Anime Realistic',
                'description': 'High-quality anime style with realistic lighting and details',
                'base_prompt': 'masterpiece, best quality, 1girl, anime style, realistic lighting, detailed face, beautiful eyes, soft skin, high resolution',
                'negative_prompt': 'worst quality, low quality, blurry, distorted, deformed, ugly, bad anatomy, extra limbs, missing limbs',
                'recommended_steps': 30,
                'recommended_cfg': 7.5,
                'recommended_sampler': 'DPM++ 2M Karras',
            },
            {
                'name': 'Kawaii Cute',
                'description': 'Super cute kawaii style with big eyes and soft colors',
                'base_prompt': 'kawaii, cute, 1girl, big eyes, soft colors, pastel, adorable, sweet smile, chibi style, high quality',
                'negative_prompt': 'realistic, dark, scary, mature, serious expression, low quality',
                'recommended_steps': 25,
                'recommended_cfg': 6.0,
                'recommended_sampler': 'Euler a',
            },
            {
                'name': 'Photorealistic',
                'description': 'Ultra-realistic human-like appearance',
                'base_prompt': 'photorealistic, ultra detailed, 8k, professional photography, natural lighting, perfect skin, beautiful woman',
                'negative_prompt': 'anime, cartoon, drawn, painting, artificial, fake, low quality, blurry',
                'recommended_steps': 40,
                'recommended_cfg': 8.0,
                'recommended_sampler': 'DPM++ SDE Karras',
            },
            {
                'name': 'Fantasy Art',
                'description': 'Fantasy themed with magical elements',
                'base_prompt': 'fantasy art, magical, ethereal, 1girl, beautiful, fantasy background, magical lighting, detailed',
                'negative_prompt': 'modern, realistic, plain, boring, low quality',
                'recommended_steps': 35,
                'recommended_cfg': 7.0,
                'recommended_sampler': 'DPM++ 2M Karras',
            },
        ]
        
        for style_data in styles:
            style, created = GenerationStyle.objects.get_or_create(
                name=style_data['name'],
                defaults=style_data
            )
            if created:
                self.stdout.write(f'  ✓ Created style: {style.name}')
            else:
                self.stdout.write(f'  ✓ Style exists: {style.name}')

    def setup_comfyui_servers(self):
        """Set up ComfyUI server configurations"""
        self.stdout.write('⚙️ Setting up ComfyUI servers...')
        
        servers = [
            {
                'name': 'main-server',
                'url': 'http://localhost:8188',
                'description': 'Main ComfyUI server for character generation',
                'is_online': False,  # Will be updated when server is actually running
                'max_queue_size': 10,
                'supports_video': True,
                'gpu_memory': '12GB',
            },
            {
                'name': 'video-server',
                'url': 'http://localhost:8189',
                'description': 'Dedicated server for video generation',
                'is_online': False,
                'max_queue_size': 5,
                'supports_video': True,
                'gpu_memory': '24GB',
            },
        ]
        
        for server_data in servers:
            server, created = ComfyUIServer.objects.get_or_create(
                name=server_data['name'],
                defaults=server_data
            )
            if created:
                self.stdout.write(f'  ✓ Created server: {server.name}')
            else:
                self.stdout.write(f'  ✓ Server exists: {server.name}')

    def setup_video_settings(self):
        """Set up video generation settings"""
        self.stdout.write('🎬 Setting up video settings...')
        
        video_settings = [
            {
                'name': 'High Quality Dance',
                'description': 'High quality dance video generation with smooth motion',
                'default_duration': 15.0,
                'default_fps': 24,
                'default_resolution': '1024x576',
                'default_motion_strength': 0.8,
                'default_camera_movement': 'static',
                'recommended_steps': 25,
                'recommended_cfg': 7.0,
            },
            {
                'name': 'Talking Head',
                'description': 'Character talking head video for conversations',
                'default_duration': 10.0,
                'default_fps': 30,
                'default_resolution': '1024x576',
                'default_motion_strength': 0.3,
                'default_camera_movement': 'subtle',
                'recommended_steps': 20,
                'recommended_cfg': 6.5,
            },
            {
                'name': 'Image to Video',
                'description': 'Convert static images to animated videos',
                'default_duration': 8.0,
                'default_fps': 24,
                'default_resolution': '1024x576',
                'default_motion_strength': 0.5,
                'default_camera_movement': 'zoom',
                'recommended_steps': 20,
                'recommended_cfg': 7.0,
            },
            {
                'name': 'Quick Preview',
                'description': 'Fast, lower quality video for previews',
                'default_duration': 5.0,
                'default_fps': 12,
                'default_resolution': '512x288',
                'default_motion_strength': 0.6,
                'default_camera_movement': 'static',
                'recommended_steps': 15,
                'recommended_cfg': 6.0,
            },
        ]
        
        for setting_data in video_settings:
            setting, created = VideoSettings.objects.get_or_create(
                name=setting_data['name'],
                defaults=setting_data
            )
            if created:
                self.stdout.write(f'  ✓ Created video setting: {setting.name}')
            else:
                self.stdout.write(f'  ✓ Video setting exists: {setting.name}')

    def create_admin_user(self, username, email, password):
        """Create admin user"""
        self.stdout.write('👤 Creating admin user...')
        
        if User.objects.filter(username=username).exists():
            self.stdout.write(f'  ⚠️ Admin user "{username}" already exists')
            return
        
        admin_user = User.objects.create_superuser(
            username=username,
            email=email,
            password=password
        )
        
        # Create creator profile for admin
        creator_profile = CreatorProfile.objects.create(
            user=admin_user,
            display_name='Platform Administrator',
            bio='Official platform administrator account for managing the VGirl platform.',
            is_verified=True,
        )
        
        self.stdout.write(f'  ✅ Created admin user: {username}')
        self.stdout.write(f'  📧 Email: {email}')
        self.stdout.write(f'  🔑 Password: {password}')

    def print_summary(self):
        """Print setup summary"""
        self.stdout.write('\n' + '='*60)
        self.stdout.write(self.style.SUCCESS('🎉 VGirl Platform Setup Complete!'))
        self.stdout.write('='*60)
        
        self.stdout.write(f"""
📊 SETUP SUMMARY:
├── 🎨 Generation Styles: {GenerationStyle.objects.count()}
├── ⚙️  ComfyUI Servers: {ComfyUIServer.objects.count()}
├── 🎬 Video Settings: {VideoSettings.objects.count()}
├── 👤 Users: {User.objects.count()}
└── 🌟 Creator Profiles: {CreatorProfile.objects.count()}

🚀 NEXT STEPS:
1. Start Redis server: redis-server
2. Start Celery worker: celery -A ggen worker -l info
3. Start Django server: python manage.py runserver
4. Access API docs: http://localhost:8000/api/docs/
5. Run demo data: python demo_vgirl_platform.py

💡 OPTIONAL SERVICES:
• ComfyUI Server: Start at http://localhost:8188
• Flower (Celery monitoring): celery -A ggen flower
• WebSocket chat: ws://localhost:8000/ws/chat/<session_id>/

🌸 Your VGirl Platform is ready for AI-powered virtual character generation!
        """)
        
        self.stdout.write('='*60)
