from __future__ import absolute_import, unicode_literals
from celery import shared_task
from django.utils import timezone
from django.core.files.base import ContentFile
import requests
import json
import uuid
import time
from io import BytesIO
from PIL import Image as PILImage

from .models import GenerationQueue, ComfyUIServer, Character, CharacterImage
from .comfyui_workflows import get_character_generation_workflow, get_face_swap_workflow


@shared_task
def process_generation_queue():
    """Process pending generation requests"""
    pending_requests = GenerationQueue.objects.filter(status='pending').order_by('created_at')
    
    for request in pending_requests:
        # Find available server
        available_server = find_available_server(request.request_type)
        if available_server:
            # Start processing
            request.status = 'processing'
            request.started_at = timezone.now()
            request.server_used = available_server.name
            request.save()
            
            # Queue the actual generation task
            if request.request_type == 'character_gen':
                generate_character_image.delay(request.id)
            elif request.request_type == 'face_swap':
                process_face_swap.delay(request.id)


@shared_task
def generate_character_image(request_id):
    """Generate character image using ComfyUI"""
    try:
        request = GenerationQueue.objects.get(id=request_id)
        character = request.character
        
        # Get server
        server = ComfyUIServer.objects.get(name=request.server_used)
        
        # Build workflow
        workflow = get_character_generation_workflow(
            character=character,
            prompt=request.prompt,
            negative_prompt=request.negative_prompt,
            style=request.style,
            resolution=request.resolution
        )
        
        # Send to ComfyUI
        response = send_to_comfyui(server, workflow, request_id)
        
        if response.get('success'):
            # Monitor progress
            monitor_generation_progress.delay(request_id, server.id)
        else:
            # Mark as failed
            request.status = 'failed'
            request.error_message = response.get('error', 'Unknown error')
            request.completed_at = timezone.now()
            request.save()
            
    except Exception as e:
        # Mark as failed
        try:
            request = GenerationQueue.objects.get(id=request_id)
            request.status = 'failed'
            request.error_message = str(e)
            request.completed_at = timezone.now()
            request.save()
        except:
            pass


@shared_task
def monitor_generation_progress(request_id, server_id):
    """Monitor generation progress and update status"""
    try:
        request = GenerationQueue.objects.get(id=request_id)
        server = ComfyUIServer.objects.get(id=server_id)
        
        max_attempts = 300  # 5 minutes with 1-second intervals
        attempts = 0
        
        while attempts < max_attempts:
            # Check progress via ComfyUI API
            progress_data = check_generation_progress(server, request_id)
            
            if progress_data:
                if progress_data.get('status') == 'completed':
                    # Download and save result
                    image_url = progress_data.get('image_url')
                    if image_url:
                        save_generated_image.delay(request_id, image_url)
                    break
                elif progress_data.get('status') == 'failed':
                    request.status = 'failed'
                    request.error_message = progress_data.get('error', 'Generation failed')
                    request.completed_at = timezone.now()
                    request.save()
                    break
                else:
                    # Update progress
                    progress = progress_data.get('progress', 0)
                    current_step = progress_data.get('current_step', '')
                    
                    request.progress_percentage = progress
                    request.current_step = current_step
                    request.save()
            
            attempts += 1
            time.sleep(1)
        
        # Timeout handling
        if attempts >= max_attempts:
            request.status = 'failed'
            request.error_message = 'Generation timeout'
            request.completed_at = timezone.now()
            request.save()
            
    except Exception as e:
        try:
            request = GenerationQueue.objects.get(id=request_id)
            request.status = 'failed'
            request.error_message = f"Monitoring error: {str(e)}"
            request.completed_at = timezone.now()
            request.save()
        except:
            pass


@shared_task
def save_generated_image(request_id, image_url):
    """Download and save the generated image"""
    try:
        request = GenerationQueue.objects.get(id=request_id)
        
        # Download image
        response = requests.get(image_url, timeout=30)
        response.raise_for_status()
        
        # Validate image
        image = PILImage.open(BytesIO(response.content))
        
        # Save to CharacterImage
        image_name = f"{request.character.name}_{uuid.uuid4()}.png"
        image_content = ContentFile(response.content, name=image_name)
        
        character_image = CharacterImage.objects.create(
            character=request.character,
            image=image_content,
            image_type='generated',
            prompt_used=request.prompt,
            negative_prompt=request.negative_prompt,
            style_used=request.style,
            resolution=request.resolution,
        )
        
        # Update request
        request.status = 'completed'
        request.progress_percentage = 100
        request.completed_at = timezone.now()
        request.result_image = character_image
        request.save()
        
    except Exception as e:
        try:
            request = GenerationQueue.objects.get(id=request_id)
            request.status = 'failed'
            request.error_message = f"Image save error: {str(e)}"
            request.completed_at = timezone.now()
            request.save()
        except:
            pass


@shared_task
def process_face_swap(request_id):
    """Process face swap request"""
    try:
        request = GenerationQueue.objects.get(id=request_id)
        character = request.character
        
        # Get reference images
        reference_images = character.images.filter(image_type='reference')
        if not reference_images.exists():
            raise Exception("No reference images found for character")
        
        server = ComfyUIServer.objects.get(name=request.server_used)
        
        # Build face swap workflow
        workflow = get_face_swap_workflow(
            character=character,
            reference_image=reference_images.first(),
            target_prompt=request.prompt,
            style=request.style
        )
        
        # Send to ComfyUI
        response = send_to_comfyui(server, workflow, request_id)
        
        if response.get('success'):
            monitor_generation_progress.delay(request_id, server.id)
        else:
            request.status = 'failed'
            request.error_message = response.get('error', 'Unknown error')
            request.completed_at = timezone.now()
            request.save()
            
    except Exception as e:
        try:
            request = GenerationQueue.objects.get(id=request_id)
            request.status = 'failed'
            request.error_message = str(e)
            request.completed_at = timezone.now()
            request.save()
        except:
            pass


@shared_task
def cleanup_old_requests():
    """Clean up old completed/failed requests"""
    from datetime import timedelta
    cutoff_date = timezone.now() - timedelta(days=7)
    
    old_requests = GenerationQueue.objects.filter(
        completed_at__lt=cutoff_date,
        status__in=['completed', 'failed']
    )
    
    count = old_requests.count()
    old_requests.delete()
    
    return f"Cleaned up {count} old requests"


@shared_task
def ping_servers():
    """Ping all ComfyUI servers to check status"""
    servers = ComfyUIServer.objects.filter(is_active=True)
    
    for server in servers:
        try:
            response = requests.get(f"{server.url}/ping", timeout=5)
            if response.status_code == 200:
                server.is_online = True
                server.last_ping = timezone.now()
            else:
                server.is_online = False
        except:
            server.is_online = False
        
        server.save()


def find_available_server(request_type):
    """Find an available server for the request type"""
    servers = ComfyUIServer.objects.filter(
        is_active=True,
        is_online=True
    )
    
    # Filter by capabilities
    if request_type == 'character_gen':
        servers = servers.filter(supports_character_gen=True)
    elif request_type == 'face_swap':
        servers = servers.filter(supports_face_swap=True)
    elif request_type == 'style_transfer':
        servers = servers.filter(supports_style_transfer=True)
    
    # Find least loaded server
    best_server = None
    lowest_load = float('inf')
    
    for server in servers:
        load = server.get_load_percentage()
        if load < lowest_load and server.current_queue_size < server.max_queue_size:
            lowest_load = load
            best_server = server
    
    return best_server


def send_to_comfyui(server, workflow, request_id):
    """Send workflow to ComfyUI server"""
    try:
        headers = {'Content-Type': 'application/json'}
        
        # Add authentication if needed
        if server.auth_method == 'token' and server.auth_token:
            headers['Authorization'] = f'Bearer {server.auth_token}'
        
        payload = {
            'workflow': workflow,
            'client_id': str(request_id),
        }
        
        response = requests.post(
            f"{server.url}/api/generate",
            json=payload,
            headers=headers,
            timeout=30
        )
        
        if response.status_code == 200:
            return {'success': True, 'data': response.json()}
        else:
            return {'success': False, 'error': f'HTTP {response.status_code}: {response.text}'}
            
    except Exception as e:
        return {'success': False, 'error': str(e)}


def check_generation_progress(server, request_id):
    """Check generation progress from ComfyUI server"""
    try:
        headers = {}
        if server.auth_method == 'token' and server.auth_token:
            headers['Authorization'] = f'Bearer {server.auth_token}'
        
        response = requests.get(
            f"{server.url}/api/progress/{request_id}",
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            return None
            
    except Exception:
        return None
