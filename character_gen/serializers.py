from rest_framework import serializers
from django.contrib.auth.models import User
from .models import (
    Character, CharacterImage, GenerationQueue, 
    ComfyUIServer, GenerationStyle, UserPreferences,
    ChatSession, ChatMessage, ContentPack, Purchase, Review, CreatorProfile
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


# =============================================================================
# AI CHAT SERIALIZERS
# =============================================================================

class ChatMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatMessage
        fields = [
            'id', 'sender_type', 'message_text', 'model_used', 'tokens_used',
            'generation_time', 'created_at', 'is_edited'
        ]
        read_only_fields = ['id', 'created_at']


class ChatSessionSerializer(serializers.ModelSerializer):
    character_name = serializers.CharField(source='character.name', read_only=True)
    character_avatar = serializers.SerializerMethodField()
    latest_message = serializers.SerializerMethodField()
    
    class Meta:
        model = ChatSession
        fields = [
            'id', 'character', 'character_name', 'character_avatar',
            'session_name', 'is_active', 'temperature', 'max_tokens',
            'created_at', 'last_message_at', 'total_messages', 'latest_message'
        ]
        read_only_fields = ['id', 'created_at', 'last_message_at', 'total_messages']
    
    def get_character_avatar(self, obj):
        avatar_image = obj.character.images.filter(image_type='avatar').first()
        if avatar_image and avatar_image.image:
            return avatar_image.image.url
        return None
    
    def get_latest_message(self, obj):
        latest = obj.messages.last()
        if latest:
            return ChatMessageSerializer(latest).data
        return None


# =============================================================================
# MARKETPLACE SERIALIZERS
# =============================================================================

class ContentPackSerializer(serializers.ModelSerializer):
    creator_username = serializers.CharField(source='creator.username', read_only=True)
    character_name = serializers.CharField(source='character.name', read_only=True)
    character_avatar = serializers.SerializerMethodField()
    preview_images = serializers.SerializerMethodField()
    is_owned = serializers.SerializerMethodField()
    
    class Meta:
        model = ContentPack
        fields = [
            'id', 'character', 'character_name', 'character_avatar',
            'creator', 'creator_username', 'title', 'description', 'tags',
            'price', 'discount_price', 'image_count', 'video_count',
            'total_file_size', 'is_published', 'is_featured', 'content_rating',
            'total_sales', 'total_revenue', 'rating_average', 'rating_count',
            'view_count', 'created_at', 'updated_at', 'preview_images', 'is_owned'
        ]
        read_only_fields = [
            'id', 'creator', 'total_sales', 'total_revenue', 'rating_average',
            'rating_count', 'view_count', 'created_at', 'updated_at'
        ]
    
    def get_character_avatar(self, obj):
        avatar_image = obj.character.images.filter(image_type='avatar').first()
        if avatar_image and avatar_image.image:
            return avatar_image.image.url
        return None
    
    def get_preview_images(self, obj):
        preview_images = obj.character.images.filter(is_public=True)[:3]
        return [img.image.url for img in preview_images if img.image]
    
    def get_is_owned(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return Purchase.objects.filter(
                buyer=request.user,
                content_pack=obj,
                status='completed'
            ).exists()
        return False


class PurchaseSerializer(serializers.ModelSerializer):
    content_pack_title = serializers.CharField(source='content_pack.title', read_only=True)
    character_name = serializers.CharField(source='content_pack.character.name', read_only=True)
    
    class Meta:
        model = Purchase
        fields = [
            'id', 'content_pack', 'content_pack_title', 'character_name',
            'price_paid', 'payment_method', 'transaction_id', 'status',
            'download_count', 'max_downloads', 'access_expires_at', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class ReviewSerializer(serializers.ModelSerializer):
    reviewer_username = serializers.CharField(source='reviewer.username', read_only=True)
    content_pack_title = serializers.CharField(source='content_pack.title', read_only=True)
    
    class Meta:
        model = Review
        fields = [
            'id', 'reviewer', 'reviewer_username', 'content_pack',
            'content_pack_title', 'rating', 'title', 'review_text',
            'is_approved', 'is_helpful_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'reviewer', 'is_approved', 'is_helpful_count', 'created_at', 'updated_at']


class CreatorProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = CreatorProfile
        fields = [
            'user', 'username', 'display_name', 'bio', 'avatar',
            'website_url', 'twitter_url', 'instagram_url',
            'total_characters', 'total_content_packs', 'total_sales',
            'total_earnings', 'follower_count', 'is_verified',
            'is_accepting_commissions', 'commission_rate',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'user', 'total_characters', 'total_content_packs', 'total_sales',
            'total_earnings', 'follower_count', 'is_verified', 'created_at', 'updated_at'
        ]
