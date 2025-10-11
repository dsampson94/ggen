from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.core.files.base import ContentFile
from django.utils import timezone
from django.db.models import Q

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
