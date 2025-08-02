from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.core.files.base import ContentFile
from django.utils import timezone
from django.db.models import Q, F, Avg

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample

import uuid
import json
from PIL import Image as PILImage
from io import BytesIO

from .models import (
    Character, CharacterImage, GenerationQueue, 
    ComfyUIServer, GenerationStyle, UserPreferences
)
from .serializers import (
    CharacterSerializer, CharacterImageSerializer, 
    GenerationQueueSerializer, GenerationRequestSerializer
)


@extend_schema(
    summary="Get current user info",
    responses={200: {'type': 'object', 'properties': {'username': {'type': 'string'}, 'id': {'type': 'integer'}}}}
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def whoami(request):
    """Get current authenticated user information"""
    return Response({
        'id': request.user.id,
        'username': request.user.username,
        'email': request.user.email,
        'is_staff': request.user.is_staff,
    })


@extend_schema(
    summary="List user's characters",
    responses={200: CharacterSerializer(many=True)}
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_characters(request):
    """List all characters created by the current user"""
    characters = Character.objects.filter(creator=request.user, is_active=True)
    serializer = CharacterSerializer(characters, many=True)
    return Response(serializer.data)


@extend_schema(
    summary="Create a new character",
    request=CharacterSerializer,
    responses={201: CharacterSerializer}
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_character(request):
    """Create a new character"""
    serializer = CharacterSerializer(data=request.data)
    if serializer.is_valid():
        character = serializer.save(creator=request.user)
        return Response(CharacterSerializer(character).data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(
    summary="Get character details",
    responses={200: CharacterSerializer}
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def character_detail(request, character_id):
    """Get details of a specific character"""
    character = get_object_or_404(Character, id=character_id, creator=request.user)
    serializer = CharacterSerializer(character)
    return Response(serializer.data)


@extend_schema(
    summary="Update character",
    request=CharacterSerializer,
    responses={200: CharacterSerializer}
)
@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def update_character(request, character_id):
    """Update a character"""
    character = get_object_or_404(Character, id=character_id, creator=request.user)
    serializer = CharacterSerializer(character, data=request.data, partial=request.method == 'PATCH')
    if serializer.is_valid():
        character = serializer.save()
        return Response(CharacterSerializer(character).data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(
    summary="Delete character",
    responses={204: None}
)
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_character(request, character_id):
    """Delete a character (soft delete)"""
    character = get_object_or_404(Character, id=character_id, creator=request.user)
    character.is_active = False
    character.save()
    return Response(status=status.HTTP_204_NO_CONTENT)


@extend_schema(
    summary="Generate character image",
    request=GenerationRequestSerializer,
    responses={201: GenerationQueueSerializer}
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def generate_character_image(request):
    """Queue a character image generation request"""
    character_id = request.data.get('character_id')
    prompt = request.data.get('prompt')
    style = request.data.get('style', 'photorealistic')
    resolution = request.data.get('resolution', '1024x1024')
    negative_prompt = request.data.get('negative_prompt', '')
    
    if not character_id or not prompt:
        return Response(
            {'error': 'character_id and prompt are required'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    character = get_object_or_404(Character, id=character_id, creator=request.user)
    
    # Create generation request
    generation_request = GenerationQueue.objects.create(
        character=character,
        creator=request.user,
        request_type='character_gen',
        prompt=prompt,
        negative_prompt=negative_prompt,
        style=style,
        resolution=resolution,
    )
    
    # TODO: Queue the actual generation task
    # queue_generation_task.delay(generation_request.id)
    
    serializer = GenerationQueueSerializer(generation_request)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@extend_schema(
    summary="Get generation queue status",
    responses={200: GenerationQueueSerializer(many=True)}
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def generation_queue_status(request):
    """Get status of user's generation requests"""
    queue_items = GenerationQueue.objects.filter(creator=request.user).order_by('-created_at')[:20]
    serializer = GenerationQueueSerializer(queue_items, many=True)
    return Response(serializer.data)


@extend_schema(
    summary="Get specific generation request status",
    responses={200: GenerationQueueSerializer}
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def generation_request_status(request, request_id):
    """Get status of a specific generation request"""
    generation_request = get_object_or_404(GenerationQueue, id=request_id, creator=request.user)
    serializer = GenerationQueueSerializer(generation_request)
    return Response(serializer.data)


@extend_schema(
    summary="Upload character reference image",
    responses={201: CharacterImageSerializer}
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def upload_character_image(request, character_id):
    """Upload a reference image for a character"""
    character = get_object_or_404(Character, id=character_id, creator=request.user)
    
    if 'image' not in request.FILES:
        return Response({'error': 'No image provided'}, status=status.HTTP_400_BAD_REQUEST)
    
    image_file = request.FILES['image']
    image_type = request.data.get('image_type', 'reference')
    
    # Validate image
    try:
        img = PILImage.open(image_file)
        img.verify()
    except Exception:
        return Response({'error': 'Invalid image file'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Create image record
    character_image = CharacterImage.objects.create(
        character=character,
        image=image_file,
        image_type=image_type,
        is_public=request.data.get('is_public', False)
    )
    
    serializer = CharacterImageSerializer(character_image)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@extend_schema(
    summary="List character images",
    responses={200: CharacterImageSerializer(many=True)}
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_character_images(request, character_id):
    """List all images for a character"""
    character = get_object_or_404(Character, id=character_id, creator=request.user)
    images = CharacterImage.objects.filter(character=character)
    serializer = CharacterImageSerializer(images, many=True)
    return Response(serializer.data)


@extend_schema(
    summary="Get available generation styles",
    responses={200: {'type': 'array', 'items': {'type': 'object'}}}
)
@api_view(['GET'])
def list_generation_styles(request):
    """List all available generation styles"""
    styles = GenerationStyle.objects.filter(is_active=True)
    data = [{
        'name': style.name,
        'description': style.description,
        'recommended_steps': style.recommended_steps,
        'recommended_cfg': style.recommended_cfg,
    } for style in styles]
    return Response(data)


@extend_schema(
    summary="Get server status",
    responses={200: {'type': 'object'}}
)
@api_view(['GET'])
def server_status(request):
    """Get status of ComfyUI servers"""
    servers = ComfyUIServer.objects.filter(is_active=True)
    total_servers = servers.count()
    online_servers = servers.filter(is_online=True).count()
    total_queue_size = sum(server.current_queue_size for server in servers)
    
    return Response({
        'total_servers': total_servers,
        'online_servers': online_servers,
        'total_queue_size': total_queue_size,
        'servers': [{
            'name': server.name,
            'is_online': server.is_online,
            'queue_size': server.current_queue_size,
            'load_percentage': server.get_load_percentage(),
        } for server in servers]
    })


@extend_schema(
    summary="Generate character video",
    request=GenerationRequestSerializer,
    responses={201: GenerationQueueSerializer}
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def generate_character_video(request):
    """Queue a character video generation request"""
    character_id = request.data.get('character_id')
    prompt = request.data.get('prompt')
    style = request.data.get('style', 'photorealistic')
    resolution = request.data.get('resolution', '1024x576')
    duration = request.data.get('duration', 3.0)
    fps = request.data.get('fps', 24)
    motion_strength = request.data.get('motion_strength', 0.7)
    camera_movement = request.data.get('camera_movement', 'static')
    negative_prompt = request.data.get('negative_prompt', '')
    
    if not character_id or not prompt:
        return Response(
            {'error': 'character_id and prompt are required'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    character = get_object_or_404(Character, id=character_id, creator=request.user)
    
    # Create video generation request
    generation_request = GenerationQueue.objects.create(
        character=character,
        creator=request.user,
        request_type='video_gen',
        prompt=prompt,
        negative_prompt=negative_prompt,
        style=style,
        resolution=resolution,
        duration=duration,
        fps=fps,
        motion_strength=motion_strength,
        camera_movement=camera_movement,
    )
    
    # TODO: Queue the actual video generation task
    # queue_video_generation_task.delay(generation_request.id)
    
    serializer = GenerationQueueSerializer(generation_request)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@extend_schema(
    summary="Image to video generation",
    responses={201: GenerationQueueSerializer}
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def image_to_video_request(request):
    """Convert an existing character image to video"""
    character_id = request.data.get('character_id')
    source_image_id = request.data.get('source_image_id')
    prompt = request.data.get('prompt', 'smooth motion, natural movement')
    duration = request.data.get('duration', 3.0)
    fps = request.data.get('fps', 24)
    motion_strength = request.data.get('motion_strength', 0.7)
    camera_movement = request.data.get('camera_movement', 'static')
    
    if not character_id or not source_image_id:
        return Response(
            {'error': 'character_id and source_image_id are required'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    character = get_object_or_404(Character, id=character_id, creator=request.user)
    source_image = get_object_or_404(CharacterImage, id=source_image_id, character=character)
    
    # Create image-to-video request
    generation_request = GenerationQueue.objects.create(
        character=character,
        creator=request.user,
        request_type='image_to_video',
        prompt=prompt,
        style=source_image.style_used or 'photorealistic',
        resolution=source_image.resolution or '1024x576',
        duration=duration,
        fps=fps,
        motion_strength=motion_strength,
        camera_movement=camera_movement,
        source_image=source_image,
    )
    
    serializer = GenerationQueueSerializer(generation_request)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@extend_schema(
    summary="Dance video generation",
    responses={201: GenerationQueueSerializer}
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def dance_video_request(request):
    """Generate a dance video with the character"""
    character_id = request.data.get('character_id')
    dance_style = request.data.get('dance_style', 'modern dance')
    music_genre = request.data.get('music_genre', 'pop')
    duration = request.data.get('duration', 10.0)
    fps = request.data.get('fps', 24)
    
    if not character_id:
        return Response(
            {'error': 'character_id is required'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    character = get_object_or_404(Character, id=character_id, creator=request.user)
    
    prompt = f"{character.description or 'woman'} dancing {dance_style}, {music_genre} music style, fluid movements, professional choreography"
    
    # Create dance video request
    generation_request = GenerationQueue.objects.create(
        character=character,
        creator=request.user,
        request_type='dance_video',
        prompt=prompt,
        style=character.preferred_style,
        resolution='1024x576',
        duration=duration,
        fps=fps,
        motion_strength=0.9,  # High motion for dance
        camera_movement='orbit',
    )
    
    serializer = GenerationQueueSerializer(generation_request)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@extend_schema(
    summary="Talking head video generation",
    responses={201: GenerationQueueSerializer}
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def talking_head_request(request):
    """Generate a talking head video"""
    character_id = request.data.get('character_id')
    text_to_speak = request.data.get('text_to_speak')
    voice_style = request.data.get('voice_style', 'natural')
    source_image_id = request.data.get('source_image_id')
    
    if not character_id or not text_to_speak:
        return Response(
            {'error': 'character_id and text_to_speak are required'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    character = get_object_or_404(Character, id=character_id, creator=request.user)
    source_image = None
    
    if source_image_id:
        source_image = get_object_or_404(CharacterImage, id=source_image_id, character=character)
    
    # Create talking head request
    generation_request = GenerationQueue.objects.create(
        character=character,
        creator=request.user,
        request_type='talking_head',
        prompt=f"talking, speaking, {voice_style} expression, lip sync, natural facial movements",
        style=character.preferred_style,
        resolution='1024x576',
        duration=len(text_to_speak.split()) * 0.5,  # Rough estimate based on word count
        fps=30,  # Higher FPS for lip sync
        motion_strength=0.3,  # Subtle motion for talking
        camera_movement='static',
        source_image=source_image,
    )
    
    serializer = GenerationQueueSerializer(generation_request)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@extend_schema(
    summary="Get video settings presets",
    responses={200: {'type': 'array', 'items': {'type': 'object'}}}
)
@api_view(['GET'])
def list_video_settings(request):
    """List all available video settings presets"""
    from .models import VideoSettings
    settings = VideoSettings.objects.filter(is_active=True)
    data = [{
        'name': setting.name,
        'description': setting.description,
        'default_duration': setting.default_duration,
        'default_fps': setting.default_fps,
        'default_resolution': setting.default_resolution,
        'default_motion_strength': setting.default_motion_strength,
        'default_camera_movement': setting.default_camera_movement,
    } for setting in settings]
    return Response(data)


@extend_schema(
    summary="Face swap request",
    responses={201: GenerationQueueSerializer}
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def face_swap_request(request):
    """Request face swap on an image"""
    character_id = request.data.get('character_id')
    source_image_id = request.data.get('source_image_id')
    
    if not character_id or not source_image_id:
        return Response(
            {'error': 'character_id and source_image_id are required'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    character = get_object_or_404(Character, id=character_id, creator=request.user)
    source_image = get_object_or_404(CharacterImage, id=source_image_id)
    
    # Create face swap request
    generation_request = GenerationQueue.objects.create(
        character=character,
        creator=request.user,
        request_type='face_swap',
        prompt=f"Face swap using character: {character.name}",
        style=request.data.get('style', 'photorealistic'),
    )
    
    serializer = GenerationQueueSerializer(generation_request)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


# =============================================================================
# AI CHAT API ENDPOINTS
# =============================================================================

from .models import ChatSession, ChatMessage

@extend_schema(
    summary="Create new chat session with character",
    request={
        'application/json': {
            'type': 'object',
            'properties': {
                'character_id': {'type': 'string', 'format': 'uuid'},
                'session_name': {'type': 'string', 'required': False},
                'temperature': {'type': 'number', 'minimum': 0.0, 'maximum': 1.0, 'default': 0.7},
                'max_tokens': {'type': 'integer', 'minimum': 50, 'maximum': 500, 'default': 150},
            },
            'required': ['character_id']
        }
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_chat_session(request):
    """Create a new chat session with an AI character"""
    character_id = request.data.get('character_id')
    if not character_id:
        return Response({'error': 'character_id is required'}, status=status.HTTP_400_BAD_REQUEST)
    
    character = get_object_or_404(Character, id=character_id)
    
    # Check if user owns character or it's public
    if not character.is_public and character.creator != request.user:
        return Response({'error': 'Character not accessible'}, status=status.HTTP_403_FORBIDDEN)
    
    chat_session = ChatSession.objects.create(
        user=request.user,
        character=character,
        session_name=request.data.get('session_name', f"Chat with {character.name}"),
        temperature=request.data.get('temperature', 0.7),
        max_tokens=request.data.get('max_tokens', 150),
    )
    
    # Create welcome message from character
    if character.chat_intro_message:
        ChatMessage.objects.create(
            session=chat_session,
            sender_type='character',
            message_text=character.chat_intro_message,
        )
        chat_session.total_messages = 1
        chat_session.save()
    
    from .serializers import ChatSessionSerializer
    serializer = ChatSessionSerializer(chat_session)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@extend_schema(
    summary="Send message in chat session",
    request={
        'application/json': {
            'type': 'object',
            'properties': {
                'message': {'type': 'string'},
            },
            'required': ['message']
        }
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_chat_message(request, session_id):
    """Send a message in a chat session and get AI response"""
    chat_session = get_object_or_404(ChatSession, id=session_id, user=request.user, is_active=True)
    message_text = request.data.get('message', '').strip()
    
    if not message_text:
        return Response({'error': 'Message cannot be empty'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Create user message
    user_message = ChatMessage.objects.create(
        session=chat_session,
        sender_type='user',
        message_text=message_text,
    )
    
    # Generate AI response (placeholder - would integrate with OpenAI/LLM)
    ai_response = generate_character_response(chat_session, message_text)
    
    ai_message = ChatMessage.objects.create(
        session=chat_session,
        sender_type='character',
        message_text=ai_response,
        model_used='gpt-3.5-turbo',  # Would be dynamic
    )
    
    # Update session stats
    chat_session.total_messages = F('total_messages') + 2
    chat_session.last_message_at = timezone.now()
    chat_session.save()
    
    from .serializers import ChatMessageSerializer
    return Response({
        'user_message': ChatMessageSerializer(user_message).data,
        'ai_message': ChatMessageSerializer(ai_message).data,
    })


def generate_character_response(chat_session, user_message):
    """Generate AI response based on character personality"""
    character = chat_session.character
    
    # Build personality context
    personality_prompt = f"""You are {character.name}, a virtual character with the following traits:
    - Personality Type: {character.get_personality_type_display()}
    - Description: {character.personality_description or 'A friendly AI character'}
    - Age: {character.age}
    - Appearance: {character.description}
    
    Respond in character, keeping responses concise and engaging. User said: "{user_message}"
    """
    
    # This would integrate with OpenAI API or local LLM
    # For now, return a simple response based on personality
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
    
    return responses.get(character.personality_type, "That's really interesting! Tell me more.")


@extend_schema(
    summary="Get chat session history",
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_chat_history(request, session_id):
    """Get chat message history for a session"""
    chat_session = get_object_or_404(ChatSession, id=session_id, user=request.user)
    messages = chat_session.messages.all()
    
    from .serializers import ChatMessageSerializer
    serializer = ChatMessageSerializer(messages, many=True)
    return Response(serializer.data)


@extend_schema(
    summary="List user's chat sessions",
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_chat_sessions(request):
    """List all chat sessions for the current user"""
    sessions = ChatSession.objects.filter(user=request.user)
    
    from .serializers import ChatSessionSerializer
    serializer = ChatSessionSerializer(sessions, many=True)
    return Response(serializer.data)


# =============================================================================
# MARKETPLACE API ENDPOINTS
# =============================================================================

from .models import ContentPack, Purchase, Review, CreatorProfile

@extend_schema(
    summary="Create new content pack",
    request={
        'application/json': {
            'type': 'object',
            'properties': {
                'character_id': {'type': 'string', 'format': 'uuid'},
                'title': {'type': 'string'},
                'description': {'type': 'string'},
                'price': {'type': 'number'},
                'tags': {'type': 'string'},
                'content_rating': {'type': 'string', 'enum': ['safe', 'suggestive', 'mature']},
            },
            'required': ['character_id', 'title', 'description', 'price']
        }
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_content_pack(request):
    """Create a new content pack for sale"""
    character_id = request.data.get('character_id')
    character = get_object_or_404(Character, id=character_id, creator=request.user)
    
    content_pack = ContentPack.objects.create(
        character=character,
        creator=request.user,
        title=request.data.get('title'),
        description=request.data.get('description'),
        price=request.data.get('price'),
        tags=request.data.get('tags', ''),
        content_rating=request.data.get('content_rating', 'safe'),
    )
    
    from .serializers import ContentPackSerializer
    serializer = ContentPackSerializer(content_pack)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@extend_schema(
    summary="Browse marketplace content packs",
    parameters=[
        OpenApiParameter(name='search', description='Search query', required=False, type=str),
        OpenApiParameter(name='content_rating', description='Content rating filter', required=False, type=str),
        OpenApiParameter(name='min_price', description='Minimum price', required=False, type=float),
        OpenApiParameter(name='max_price', description='Maximum price', required=False, type=float),
        OpenApiParameter(name='creator', description='Creator username', required=False, type=str),
        OpenApiParameter(name='tags', description='Tags to filter by', required=False, type=str),
    ]
)
@api_view(['GET'])
def browse_marketplace(request):
    """Browse published content packs in the marketplace"""
    packs = ContentPack.objects.filter(is_published=True)
    
    # Apply filters
    search = request.GET.get('search')
    if search:
        packs = packs.filter(
            Q(title__icontains=search) | 
            Q(description__icontains=search) |
            Q(tags__icontains=search)
        )
    
    content_rating = request.GET.get('content_rating')
    if content_rating:
        packs = packs.filter(content_rating=content_rating)
    
    min_price = request.GET.get('min_price')
    if min_price:
        packs = packs.filter(price__gte=min_price)
    
    max_price = request.GET.get('max_price')
    if max_price:
        packs = packs.filter(price__lte=max_price)
    
    creator = request.GET.get('creator')
    if creator:
        packs = packs.filter(creator__username=creator)
    
    tags = request.GET.get('tags')
    if tags:
        tag_list = [tag.strip() for tag in tags.split(',')]
        for tag in tag_list:
            packs = packs.filter(tags__icontains=tag)
    
    # Order by featured, then by popularity
    packs = packs.order_by('-is_featured', '-total_sales', '-created_at')
    
    from .serializers import ContentPackSerializer
    serializer = ContentPackSerializer(packs, many=True)
    return Response(serializer.data)


@extend_schema(
    summary="Purchase content pack",
    request={
        'application/json': {
            'type': 'object',
            'properties': {
                'payment_method': {'type': 'string'},
            }
        }
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def purchase_content_pack(request, pack_id):
    """Purchase a content pack"""
    content_pack = get_object_or_404(ContentPack, id=pack_id, is_published=True)
    
    # Check if user already owns this pack
    existing_purchase = Purchase.objects.filter(
        buyer=request.user, 
        content_pack=content_pack, 
        status='completed'
    ).first()
    
    if existing_purchase:
        return Response({'error': 'You already own this content pack'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Create purchase record
    purchase = Purchase.objects.create(
        buyer=request.user,
        content_pack=content_pack,
        price_paid=content_pack.discount_price or content_pack.price,
        payment_method=request.data.get('payment_method', 'credit_card'),
        status='completed',  # In real app, would be 'pending' until payment processed
    )
    
    # Update pack stats
    content_pack.total_sales = F('total_sales') + 1
    content_pack.total_revenue = F('total_revenue') + purchase.price_paid
    content_pack.save()
    
    # Update creator earnings
    creator_profile, created = CreatorProfile.objects.get_or_create(user=content_pack.creator)
    creator_profile.total_sales = F('total_sales') + 1
    creator_profile.total_earnings = F('total_earnings') + purchase.price_paid * 0.7  # 70% to creator
    creator_profile.save()
    
    from .serializers import PurchaseSerializer
    serializer = PurchaseSerializer(purchase)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@extend_schema(
    summary="Get user's purchases",
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_purchases(request):
    """Get current user's purchases"""
    purchases = Purchase.objects.filter(buyer=request.user, status='completed')
    
    from .serializers import PurchaseSerializer
    serializer = PurchaseSerializer(purchases, many=True)
    return Response(serializer.data)


@extend_schema(
    summary="Create review for content pack",
    request={
        'application/json': {
            'type': 'object',
            'properties': {
                'rating': {'type': 'integer', 'minimum': 1, 'maximum': 5},
                'title': {'type': 'string'},
                'review_text': {'type': 'string'},
            },
            'required': ['rating', 'title', 'review_text']
        }
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_review(request, pack_id):
    """Create a review for a content pack"""
    content_pack = get_object_or_404(ContentPack, id=pack_id)
    
    # Check if user purchased this pack
    purchase = get_object_or_404(
        Purchase, 
        buyer=request.user, 
        content_pack=content_pack, 
        status='completed'
    )
    
    # Check if user already reviewed this pack
    existing_review = Review.objects.filter(reviewer=request.user, content_pack=content_pack).first()
    if existing_review:
        return Response({'error': 'You have already reviewed this content pack'}, status=status.HTTP_400_BAD_REQUEST)
    
    review = Review.objects.create(
        reviewer=request.user,
        content_pack=content_pack,
        purchase=purchase,
        rating=request.data.get('rating'),
        title=request.data.get('title'),
        review_text=request.data.get('review_text'),
    )
    
    # Update pack rating
    avg_rating = Review.objects.filter(content_pack=content_pack, is_approved=True).aggregate(
        avg=Avg('rating')
    )['avg']
    content_pack.rating_average = avg_rating or 0
    content_pack.rating_count = F('rating_count') + 1
    content_pack.save()
    
    from .serializers import ReviewSerializer
    serializer = ReviewSerializer(review)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@extend_schema(
    summary="Get creator profile",
)
@api_view(['GET'])
def get_creator_profile(request, username):
    """Get creator profile and their content"""
    from django.contrib.auth.models import User
    user = get_object_or_404(User, username=username)
    
    creator_profile, created = CreatorProfile.objects.get_or_create(user=user)
    
    # Get their published content packs
    content_packs = ContentPack.objects.filter(creator=user, is_published=True)
    
    from .serializers import CreatorProfileSerializer, ContentPackSerializer
    return Response({
        'profile': CreatorProfileSerializer(creator_profile).data,
        'content_packs': ContentPackSerializer(content_packs, many=True).data,
    })


@extend_schema(
    summary="Get my creator stats",
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_creator_stats(request):
    """Get current user's creator statistics"""
    creator_profile, created = CreatorProfile.objects.get_or_create(user=request.user)
    
    # Update stats
    creator_profile.total_characters = Character.objects.filter(creator=request.user).count()
    creator_profile.total_content_packs = ContentPack.objects.filter(creator=request.user).count()
    creator_profile.save()
    
    from .serializers import CreatorProfileSerializer
    return Response(CreatorProfileSerializer(creator_profile).data)
