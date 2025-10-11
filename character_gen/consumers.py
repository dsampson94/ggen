import json
import asyncio
import ssl
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from asgiref.sync import sync_to_async, async_to_sync
from django.contrib.auth.models import AnonymousUser
from datetime import datetime, timedelta, timezone
from django.utils import timezone as django_timezone

from .models import GenerationQueue, ComfyUIServer, Character, CharacterImage


class CharacterGenConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for character generation updates"""
    
    async def connect(self):
        # Accept connection
        await self.accept()
        
        # Check if user is authenticated
        if isinstance(self.scope["user"], AnonymousUser):
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'Authentication required'
            }))
            await self.close()
            return
        
        # Join user-specific group for updates
        self.user_group_name = f'user_{self.scope["user"].id}'
        await self.channel_layer.group_add(
            self.user_group_name,
            self.channel_name
        )
        
        await self.send(text_data=json.dumps({
            'type': 'connected',
            'message': 'Connected to character generation updates'
        }))
    
    async def disconnect(self, close_code):
        # Leave user group
        if hasattr(self, 'user_group_name'):
            await self.channel_layer.group_discard(
                self.user_group_name,
                self.channel_name
            )
    
    async def receive(self, text_data):
        try:
            text_data_json = json.loads(text_data)
            message_type = text_data_json.get('type')
            
            if message_type == 'ping':
                await self.send(text_data=json.dumps({
                    'type': 'pong',
                    'timestamp': datetime.now().isoformat()
                }))
            
            elif message_type == 'subscribe_to_request':
                request_id = text_data_json.get('request_id')
                if request_id:
                    # Subscribe to specific generation request updates
                    group_name = f'generation_{request_id}'
                    await self.channel_layer.group_add(group_name, self.channel_name)
                    
                    # Send current status
                    status = await self.get_generation_status(request_id)
                    if status:
                        await self.send(text_data=json.dumps({
                            'type': 'generation_status',
                            'data': status
                        }))
            
            elif message_type == 'unsubscribe_from_request':
                request_id = text_data_json.get('request_id')
                if request_id:
                    group_name = f'generation_{request_id}'
                    await self.channel_layer.group_discard(group_name, self.channel_name)
        
        except json.JSONDecodeError:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'Invalid JSON format'
            }))
    
    # Group message handlers
    async def generation_update(self, event):
        """Handle generation progress updates"""
        await self.send(text_data=json.dumps({
            'type': 'generation_update',
            'data': event['data']
        }))
    
    async def generation_complete(self, event):
        """Handle generation completion"""
        await self.send(text_data=json.dumps({
            'type': 'generation_complete',
            'data': event['data']
        }))
    
    async def generation_error(self, event):
        """Handle generation errors"""
        await self.send(text_data=json.dumps({
            'type': 'generation_error',
            'data': event['data']
        }))
    
    @database_sync_to_async
    def get_generation_status(self, request_id):
        """Get current status of a generation request"""
        try:
            request = GenerationQueue.objects.get(
                id=request_id, 
                creator=self.scope["user"]
            )
            return {
                'id': str(request.id),
                'status': request.status,
                'progress_percentage': request.progress_percentage,
                'current_step': request.current_step,
                'total_steps': request.total_steps,
                'created_at': request.created_at.isoformat(),
                'estimated_completion_time': request.estimated_completion_time.isoformat() if request.estimated_completion_time else None,
            }
        except GenerationQueue.DoesNotExist:
            return None


class BackendConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for backend server communication"""
    
    # Class variables for managing connections and state
    comfy_servers = []
    websockets = []
    request_id_creator_map = {}
    request_id_progress_map = {}
    creator_channel_map = {}
    
    async def connect(self):
        await self.accept()
        
        # Add to backend connections
        BackendConsumer.websockets.append(self)
        
        # Load active servers
        await self.reload_servers()
        
        await self.send(text_data=json.dumps({
            'type': 'backend_connected',
            'message': 'Connected to backend system'
        }))
    
    async def disconnect(self, close_code):
        # Remove from backend connections
        if self in BackendConsumer.websockets:
            BackendConsumer.websockets.remove(self)
    
    async def receive(self, text_data):
        try:
            data = json.loads(text_data)
            message_type = data.get('type')
            
            if message_type == 'generation_progress':
                await self.handle_generation_progress(data)
            elif message_type == 'generation_complete':
                await self.handle_generation_complete(data)
            elif message_type == 'generation_error':
                await self.handle_generation_error(data)
            elif message_type == 'server_status':
                await self.handle_server_status(data)
            
        except json.JSONDecodeError:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'Invalid JSON format'
            }))
    
    async def handle_generation_progress(self, data):
        """Handle progress updates from ComfyUI servers"""
        request_id = data.get('request_id')
        progress = data.get('progress', 0)
        current_step = data.get('current_step', '')
        
        if request_id:
            # Update database
            await self.update_generation_progress(request_id, progress, current_step)
            
            # Notify user via WebSocket
            creator = BackendConsumer.request_id_creator_map.get(request_id)
            if creator and creator in BackendConsumer.creator_channel_map:
                channel_name = BackendConsumer.creator_channel_map[creator]
                await self.channel_layer.send(channel_name, {
                    'type': 'generation_update',
                    'data': {
                        'request_id': request_id,
                        'progress': progress,
                        'current_step': current_step
                    }
                })
    
    async def handle_generation_complete(self, data):
        """Handle generation completion"""
        request_id = data.get('request_id')
        image_data = data.get('image_data')
        image_url = data.get('image_url')
        
        if request_id:
            # Update database and save result
            await self.save_generation_result(request_id, image_data, image_url)
            
            # Notify user
            creator = BackendConsumer.request_id_creator_map.get(request_id)
            if creator and creator in BackendConsumer.creator_channel_map:
                channel_name = BackendConsumer.creator_channel_map[creator]
                await self.channel_layer.send(channel_name, {
                    'type': 'generation_complete',
                    'data': {
                        'request_id': request_id,
                        'image_url': image_url
                    }
                })
            
            # Clean up maps
            BackendConsumer.request_id_creator_map.pop(request_id, None)
    
    async def handle_generation_error(self, data):
        """Handle generation errors"""
        request_id = data.get('request_id')
        error_message = data.get('error_message', 'Unknown error')
        
        if request_id:
            # Update database
            await self.update_generation_error(request_id, error_message)
            
            # Notify user
            creator = BackendConsumer.request_id_creator_map.get(request_id)
            if creator and creator in BackendConsumer.creator_channel_map:
                channel_name = BackendConsumer.creator_channel_map[creator]
                await self.channel_layer.send(channel_name, {
                    'type': 'generation_error',
                    'data': {
                        'request_id': request_id,
                        'error_message': error_message
                    }
                })
            
            # Clean up maps
            BackendConsumer.request_id_creator_map.pop(request_id, None)
    
    async def handle_server_status(self, data):
        """Handle server status updates"""
        server_name = data.get('server_name')
        is_online = data.get('is_online', False)
        queue_size = data.get('queue_size', 0)
        
        if server_name:
            await self.update_server_status(server_name, is_online, queue_size)
    
    @database_sync_to_async
    def reload_servers(self):
        """Reload active ComfyUI servers"""
        BackendConsumer.comfy_servers = list(
            ComfyUIServer.objects.filter(is_active=True).values_list('url', flat=True)
        )
    
    @database_sync_to_async
    def update_generation_progress(self, request_id, progress, current_step):
        """Update generation progress in database"""
        try:
            request = GenerationQueue.objects.get(id=request_id)
            request.progress_percentage = progress
            request.current_step = current_step
            request.status = 'processing'
            if not request.started_at:
                request.started_at = django_timezone.now()
            request.save()
        except GenerationQueue.DoesNotExist:
            pass
    
    @database_sync_to_async
    def save_generation_result(self, request_id, image_data, image_url):
        """Save generation result to database"""
        try:
            request = GenerationQueue.objects.get(id=request_id)
            
            # Create character image record
            character_image = CharacterImage.objects.create(
                character=request.character,
                image_url=image_url,
                image_type='generated',
                prompt_used=request.prompt,
                negative_prompt=request.negative_prompt,
                style_used=request.style,
                resolution=request.resolution,
            )
            
            # Update request
            request.status = 'completed'
            request.progress_percentage = 100
            request.completed_at = django_timezone.now()
            request.result_image = character_image
            request.save()
            
        except GenerationQueue.DoesNotExist:
            pass
    
    @database_sync_to_async
    def update_generation_error(self, request_id, error_message):
        """Update generation error in database"""
        try:
            request = GenerationQueue.objects.get(id=request_id)
            request.status = 'failed'
            request.error_message = error_message
            request.completed_at = django_timezone.now()
            request.save()
        except GenerationQueue.DoesNotExist:
            pass
    
    @database_sync_to_async
    def update_server_status(self, server_name, is_online, queue_size):
        """Update server status in database"""
        try:
            server = ComfyUIServer.objects.get(name=server_name)
            server.is_online = is_online
            server.current_queue_size = queue_size
            server.last_ping = django_timezone.now()
            server.save()
        except ComfyUIServer.DoesNotExist:
            pass
