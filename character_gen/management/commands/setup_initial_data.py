from django.core.management.base import BaseCommand
from character_gen.models import GenerationStyle, ComfyUIServer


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
        
        self.stdout.write(
            self.style.SUCCESS('Successfully setup initial data!')
        )
        
        self.stdout.write('\nNext steps:')
        self.stdout.write('1. Configure your ComfyUI server in the admin panel')
        self.stdout.write('2. Update server URL and authentication settings')
        self.stdout.write('3. Set server to active when ready')
        self.stdout.write('4. Create a superuser account: python manage.py createsuperuser')
        self.stdout.write('5. Access admin at: http://localhost:8000/admin/')
