from django.core.management.base import BaseCommand
from character_gen.models import GenerationStyle, ComfyUIServer, VideoSettings


class Command(BaseCommand):
    help = 'Setup initial data for GGen character generation'

    def handle(self, *args, **options):
        self.stdout.write('Setting up initial data...')
        
        # Create default generation styles
        styles = [
            {
                'name': 'photorealistic',
                'description': 'High-quality photorealistic portraits with natural lighting and skin texture',
                'base_prompt': 'professional photography, highly detailed, 8k resolution, realistic skin texture, natural lighting, sharp focus',
                'negative_prompt': 'blurry, low quality, pixelated, cartoon, anime, drawing, painting, fake, artificial, plastic skin, oversaturated',
                'recommended_steps': 50,
                'recommended_cfg': 7.0,
                'recommended_sampler': 'DPM++ 2M Karras'
            },
            {
                'name': 'anime',
                'description': 'Detailed anime-style character art with vibrant colors',
                'base_prompt': 'anime style, detailed anime art, high quality, clean lineart, vibrant colors, detailed shading',
                'negative_prompt': 'blurry, low quality, pixelated, realistic, photograph, 3d render, western cartoon, bad anatomy',
                'recommended_steps': 30,
                'recommended_cfg': 8.0,
                'recommended_sampler': 'DPM++ SDE Karras'
            },
            {
                'name': 'artistic',
                'description': 'Artistic portrait style with painterly effects',
                'base_prompt': 'artistic portrait, painterly style, masterpiece, detailed brushwork, artistic lighting',
                'negative_prompt': 'blurry, low quality, pixelated, photograph, amateur, sketchy, unfinished',
                'recommended_steps': 40,
                'recommended_cfg': 6.5,
                'recommended_sampler': 'Euler a'
            },
            {
                'name': 'semi_realistic',
                'description': 'Semi-realistic style balancing realism with artistic flair',
                'base_prompt': 'semi-realistic portrait, detailed character art, professional quality, balanced style',
                'negative_prompt': 'blurry, low quality, pixelated, extreme cartoon, overly realistic, plastic',
                'recommended_steps': 35,
                'recommended_cfg': 7.5,
                'recommended_sampler': 'DPM++ 2M Karras'
            }
        ]
        
        for style_data in styles:
            style, created = GenerationStyle.objects.get_or_create(
                name=style_data['name'],
                defaults=style_data
            )
            if created:
                self.stdout.write(f'Created style: {style.name}')
            else:
                self.stdout.write(f'Style already exists: {style.name}')
        
        # Create default ComfyUI server (placeholder)
        server_data = {
            'name': 'Local ComfyUI Server',
            'url': 'http://localhost:8188',
            'auth_method': 'none',
            'is_active': False,  # Disabled by default
            'supports_character_gen': True,
            'supports_face_swap': True,
            'supports_style_transfer': True,
            'supports_video_gen': True,
            'supports_motion_video': True,
            'supports_dance_video': False,  # Requires special nodes
            'supports_talking_head': False,  # Requires special nodes
            'supports_image_to_video': True,
            'avg_generation_time': 60,
            'max_queue_size': 5
        }
        
        server, created = ComfyUIServer.objects.get_or_create(
            name=server_data['name'],
            defaults=server_data
        )
        if created:
            self.stdout.write(f'Created server: {server.name}')
        else:
            self.stdout.write(f'Server already exists: {server.name}')
        
        # Create default video settings
        video_settings = [
            {
                'name': 'Standard Video',
                'description': 'Standard quality video generation settings',
                'default_duration': 3.0,
                'default_fps': 24,
                'default_resolution': '1024x576',
                'default_motion_strength': 0.7,
                'default_camera_movement': 'static',
                'recommended_steps': 20,
                'recommended_cfg': 7.0,
                'noise_schedule': 'linear',
                'motion_bucket_id': 127
            },
            {
                'name': 'High Quality Video',
                'description': 'High quality video with smooth motion',
                'default_duration': 5.0,
                'default_fps': 30,
                'default_resolution': '1024x576',
                'default_motion_strength': 0.5,
                'default_camera_movement': 'static',
                'recommended_steps': 25,
                'recommended_cfg': 6.5,
                'noise_schedule': 'linear',
                'motion_bucket_id': 100
            },
            {
                'name': 'Short Clip',
                'description': 'Quick short video clips',
                'default_duration': 2.0,
                'default_fps': 24,
                'default_resolution': '512x512',
                'default_motion_strength': 0.8,
                'default_camera_movement': 'static',
                'recommended_steps': 15,
                'recommended_cfg': 7.5,
                'noise_schedule': 'linear',
                'motion_bucket_id': 150
            },
            {
                'name': 'Dance Video',
                'description': 'High motion settings for dance videos',
                'default_duration': 10.0,
                'default_fps': 30,
                'default_resolution': '1024x576',
                'default_motion_strength': 0.9,
                'default_camera_movement': 'orbit',
                'recommended_steps': 20,
                'recommended_cfg': 7.0,
                'noise_schedule': 'linear',
                'motion_bucket_id': 200
            }
        ]
        
        for setting_data in video_settings:
            setting, created = VideoSettings.objects.get_or_create(
                name=setting_data['name'],
                defaults=setting_data
            )
            if created:
                self.stdout.write(f'Created video setting: {setting.name}')
            else:
                self.stdout.write(f'Video setting already exists: {setting.name}')
        
        self.stdout.write(
            self.style.SUCCESS('Successfully setup initial data!')
        )
        
        self.stdout.write('\nNext steps:')
        self.stdout.write('1. Configure your ComfyUI server in the admin panel')
        self.stdout.write('2. Update server URL and authentication settings')
        self.stdout.write('3. Set server to active when ready')
        self.stdout.write('4. Create a superuser account: python manage.py createsuperuser')
        self.stdout.write('5. Access admin at: http://localhost:8000/admin/')
