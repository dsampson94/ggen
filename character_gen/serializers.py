from rest_framework import serializers
from django.contrib.auth.models import User
from .models import (
    Character, CharacterImage, GenerationQueue, 
    ComfyUIServer, GenerationStyle, UserPreferences
)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']


class CharacterSerializer(serializers.ModelSerializer):
    creator = UserSerializer(read_only=True)
    image_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Character
        fields = [
            'id', 'name', 'description', 'creator', 'age', 'hair_color', 
            'eye_color', 'height', 'body_type', 'preferred_style', 
            'clothing_style', 'created_at', 'updated_at', 'is_active',
            'is_trained', 'training_status', 'image_count'
        ]
        read_only_fields = ['id', 'creator', 'created_at', 'updated_at']
    
    def get_image_count(self, obj):
        return obj.images.count()


class CharacterImageSerializer(serializers.ModelSerializer):
    character_name = serializers.CharField(source='character.name', read_only=True)
    
    class Meta:
        model = CharacterImage
        fields = [
            'id', 'character', 'character_name', 'image', 'image_url',
            'image_type', 'prompt_used', 'negative_prompt', 'style_used',
            'resolution', 'seed', 'created_at', 'is_public'
        ]
        read_only_fields = ['id', 'created_at']


class GenerationQueueSerializer(serializers.ModelSerializer):
    character_name = serializers.CharField(source='character.name', read_only=True)
    creator_username = serializers.CharField(source='creator.username', read_only=True)
    estimated_completion_time = serializers.DateTimeField(read_only=True)
    
    class Meta:
        model = GenerationQueue
        fields = [
            'id', 'character', 'character_name', 'creator', 'creator_username',
            'request_type', 'prompt', 'negative_prompt', 'style', 'resolution',
            'status', 'progress_percentage', 'current_step', 'total_steps',
            'result_image', 'error_message', 'created_at', 'started_at',
            'completed_at', 'estimated_completion_time', 'server_used'
        ]
        read_only_fields = [
            'id', 'creator', 'status', 'progress_percentage', 'current_step',
            'result_image', 'error_message', 'created_at', 'started_at',
            'completed_at', 'estimated_completion_time', 'server_used'
        ]


class GenerationRequestSerializer(serializers.Serializer):
    """Serializer for generation requests"""
    character_id = serializers.UUIDField()
    prompt = serializers.CharField(max_length=2000)
    negative_prompt = serializers.CharField(max_length=2000, required=False, allow_blank=True)
    style = serializers.CharField(max_length=100, required=False, default='photorealistic')
    resolution = serializers.CharField(max_length=20, required=False, default='1024x1024')
    request_type = serializers.ChoiceField(
        choices=[
            ('character_gen', 'Character Generation'),
            ('face_swap', 'Face Swap'),
            ('style_transfer', 'Style Transfer'),
            ('outfit_change', 'Outfit Change'),
            ('pose_change', 'Pose Change'),
        ],
        default='character_gen'
    )


class ComfyUIServerSerializer(serializers.ModelSerializer):
    load_percentage = serializers.SerializerMethodField()
    
    class Meta:
        model = ComfyUIServer
        fields = [
            'id', 'name', 'url', 'is_active', 'is_online', 'last_ping',
            'supports_character_gen', 'supports_face_swap', 'supports_style_transfer',
            'avg_generation_time', 'current_queue_size', 'max_queue_size',
            'load_percentage', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'load_percentage']
    
    def get_load_percentage(self, obj):
        return obj.get_load_percentage()


class GenerationStyleSerializer(serializers.ModelSerializer):
    class Meta:
        model = GenerationStyle
        fields = [
            'name', 'description', 'base_prompt', 'negative_prompt',
            'recommended_steps', 'recommended_cfg', 'recommended_sampler',
            'is_active', 'created_at'
        ]
        read_only_fields = ['created_at']


class UserPreferencesSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserPreferences
        fields = [
            'user', 'default_style', 'default_resolution', 'enable_nsfw_filter',
            'enable_quality_filter', 'notify_on_completion', 'notify_on_failure',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['user', 'created_at', 'updated_at']
