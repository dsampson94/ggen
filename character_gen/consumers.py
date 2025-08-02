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


# =============================================================================
# AI CHAT WEBSOCKET CONSUMER
# =============================================================================

from .models import ChatSession, ChatMessage

class ChatConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for real-time chat with AI characters"""
    
    async def connect(self):
        self.session_id = self.scope['url_route']['kwargs']['session_id']
        self.chat_group_name = f'chat_{self.session_id}'
        
        # Verify user owns this chat session
        if not self.scope['user'].is_authenticated:
            await self.close()
            return
        
        try:
            await self.verify_session_access()
        except:
            await self.close()
            return
        
        # Join chat group
        await self.channel_layer.group_add(
            self.chat_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        # Send connection confirmation
        await self.send(text_data=json.dumps({
            'type': 'connection_established',
            'session_id': str(self.session_id),
            'message': 'Connected to chat session'
        }))
    
    async def disconnect(self, close_code):
        # Leave chat group
        await self.channel_layer.group_discard(
            self.chat_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        """Handle incoming WebSocket messages"""
        try:
            text_data_json = json.loads(text_data)
            message_type = text_data_json.get('type', 'chat_message')
            
            if message_type == 'chat_message':
                await self.handle_chat_message(text_data_json)
            elif message_type == 'typing_indicator':
                await self.handle_typing_indicator(text_data_json)
            
        except json.JSONDecodeError:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'Invalid JSON format'
            }))
    
    async def handle_chat_message(self, data):
        """Handle chat message from user"""
        message_text = data.get('message', '').strip()
        
        if not message_text:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'Message cannot be empty'
            }))
            return
        
        # Save user message to database
        user_message = await self.save_chat_message(message_text, 'user')
        
        # Send user message to group
        await self.channel_layer.group_send(
            self.chat_group_name,
            {
                'type': 'chat_message_broadcast',
                'message': {
                    'id': str(user_message.id),
                    'sender_type': 'user',
                    'message_text': message_text,
                    'created_at': user_message.created_at.isoformat(),
                }
            }
        )
        
        # Generate AI response
        await self.generate_ai_response(message_text)
    
    async def handle_typing_indicator(self, data):
        """Handle typing indicator"""
        is_typing = data.get('is_typing', False)
        
        await self.channel_layer.group_send(
            self.chat_group_name,
            {
                'type': 'typing_indicator_broadcast',
                'user_id': self.scope['user'].id,
                'username': self.scope['user'].username,
                'is_typing': is_typing,
            }
        )
    
    async def generate_ai_response(self, user_message):
        """Generate AI character response"""
        # Send typing indicator
        await self.channel_layer.group_send(
            self.chat_group_name,
            {
                'type': 'typing_indicator_broadcast',
                'user_id': 'ai',
                'username': 'AI Character',
                'is_typing': True,
            }
        )
        
        # Get character response (placeholder - would integrate with LLM)
        session = await self.get_chat_session()
        character = await database_sync_to_async(lambda: session.character)()
        
        ai_response = await self.get_character_response(character, user_message)
        
        # Save AI message to database
        ai_message = await self.save_chat_message(ai_response, 'character')
        
        # Stop typing indicator
        await self.channel_layer.group_send(
            self.chat_group_name,
            {
                'type': 'typing_indicator_broadcast',
                'user_id': 'ai',
                'username': 'AI Character',
                'is_thinking': False,
            }
        )
        
        # Send AI response to group
        await self.channel_layer.group_send(
            self.chat_group_name,
            {
                'type': 'chat_message_broadcast',
                'message': {
                    'id': str(ai_message.id),
                    'sender_type': 'character',
                    'message_text': ai_response,
                    'created_at': ai_message.created_at.isoformat(),
                    'model_used': 'gpt-3.5-turbo',
                }
            }
        )
    
    async def chat_message_broadcast(self, event):
        """Send chat message to WebSocket"""
        await self.send(text_data=json.dumps({
            'type': 'chat_message',
            'message': event['message']
        }))
    
    async def typing_indicator_broadcast(self, event):
        """Send typing indicator to WebSocket"""
        await self.send(text_data=json.dumps({
            'type': 'typing_indicator',
            'user_id': event['user_id'],
            'username': event['username'],
            'is_typing': event['is_typing'],
        }))
    
    @database_sync_to_async
    def verify_session_access(self):
        """Verify user has access to this chat session"""
        from django.shortcuts import get_object_or_404
        session = get_object_or_404(ChatSession, id=self.session_id, user=self.scope['user'])
        return session
    
    @database_sync_to_async
    def get_chat_session(self):
        """Get the chat session"""
        return ChatSession.objects.get(id=self.session_id)
    
    @database_sync_to_async
    def save_chat_message(self, message_text, sender_type):
        """Save chat message to database"""
        session = ChatSession.objects.get(id=self.session_id)
        message = ChatMessage.objects.create(
            session=session,
            sender_type=sender_type,
            message_text=message_text,
        )
        
        # Update session stats
        session.total_messages += 1
        session.last_message_at = django_timezone.now()
        session.save()
        
        return message
    
    async def get_character_response(self, character, user_message):
        """Generate character response based on personality"""
        # This would integrate with OpenAI API or local LLM
        # For now, return personality-based responses
        
        responses = {
            'friendly': f"That's really interesting! I love chatting about things like that. What else would you like to know about me?",
            'shy': f"Oh... *blushes* I'm not sure what to say about that. You seem really nice though...",
            'flirty': f"Mmm, you're making me blush~ Tell me more, I'm all ears... 😉",
            'intellectual': f"That's a fascinating perspective. I've been thinking about similar concepts lately. What's your take on the broader implications?",
            'mysterious': f"Interesting... there's more to that than meets the eye. Some secrets are worth keeping, don't you think?",
            'energetic': f"OMG YES! That's so exciting!! I get so pumped talking about stuff like this! What's next?!",
            'caring': f"Aww, that sounds important to you. I'm here to listen if you want to share more. How are you feeling about it?",
            'playful': f"Hehe, you're so cute when you talk about that! Want to play a game or talk about something fun?",
        }
        
        personality_type = await database_sync_to_async(lambda: character.personality_type)()
        return responses.get(personality_type, "That's really interesting! Tell me more.")
