"""
Simple API views for Replicate AI image generation
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
import logging

from .models import Character
from .serializers import CharacterSerializer
from .replicate_service import replicate_service

logger = logging.getLogger(__name__)


@extend_schema(
    summary="Generate character image with AI",
    request={
        'application/json': {
            'type': 'object',
            'properties': {
                'prompt': {'type': 'string', 'description': 'Text description of the image'},
                'style': {'type': 'string', 'description': 'Style: photorealistic, anime, or cartoon'},
                'negative_prompt': {'type': 'string', 'description': 'What to avoid in the image'},
            },
            'required': ['prompt']
        }
    },
    responses={200: CharacterSerializer}
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def generate_image(request, character_id):
    """Generate an AI image for a character using Replicate"""
    
    # Check if Replicate is configured
    if not replicate_service.is_configured():
        return Response(
            {'error': 'AI image generation is not configured. Please set REPLICATE_API_TOKEN.'},
            status=status.HTTP_503_SERVICE_UNAVAILABLE
        )
    
    # Get character
    character = get_object_or_404(Character, id=character_id, creator=request.user)
    
    # Get parameters
    prompt = request.data.get('prompt')
    style = request.data.get('style', 'photorealistic')
    negative_prompt = request.data.get('negative_prompt')
    
    if not prompt:
        return Response(
            {'error': 'prompt is required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        logger.info(f"Generating image for character {character.id}: {prompt}")
        
        # Generate image with Replicate
        image_url = replicate_service.generate_character_image(
            prompt=prompt,
            negative_prompt=negative_prompt,
            style=style
        )
        
        # Download and save the image
        image_file = replicate_service.download_image(image_url)
        character.profile_image.save(
            f'character_{character.id}_{character.name}.png',
            image_file,
            save=True
        )
        
        logger.info(f"Image saved successfully for character {character.id}")
        
        # Return updated character
        serializer = CharacterSerializer(character)
        return Response({
            'message': 'Image generated successfully',
            'character': serializer.data,
            'image_url': character.profile_image.url if character.profile_image else None
        })
        
    except Exception as e:
        logger.error(f"Error generating image: {str(e)}")
        return Response(
            {'error': f'Failed to generate image: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@extend_schema(
    summary="Check if AI generation is available",
    responses={200: {'type': 'object', 'properties': {'available': {'type': 'boolean'}}}}
)
@api_view(['GET'])
@permission_classes([AllowAny])
def check_ai_status(request):
    """Check if AI image generation is configured and available"""
    is_available = replicate_service.is_configured()
    return Response({
        'available': is_available,
        'service': 'Replicate' if is_available else None,
        'message': 'AI image generation is ready' if is_available else 'REPLICATE_API_TOKEN not configured'
    })
