from django.contrib import admin
from .models import (
    Character, CharacterImage, GenerationQueue, 
    ComfyUIServer, GenerationStyle, UserPreferences, VideoSettings,
    ChatSession, ChatMessage, ContentPack, Purchase, Review, CreatorProfile
)


@admin.register(Character)
class CharacterAdmin(admin.ModelAdmin):
    list_display = ['name', 'creator', 'age', 'preferred_style', 'is_trained', 'training_status', 'created_at']
    list_filter = ['preferred_style', 'is_trained', 'training_status', 'is_active', 'created_at']
    search_fields = ['name', 'description', 'creator__username']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Info', {
            'fields': ('name', 'description', 'creator', 'is_active')
        }),
        ('Physical Attributes', {
            'fields': ('age', 'hair_color', 'eye_color', 'height', 'body_type')
        }),
        ('Style & Preferences', {
            'fields': ('preferred_style', 'clothing_style')
        }),
        ('Training Status', {
            'fields': ('is_trained', 'training_status')
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(CharacterImage)
class CharacterImageAdmin(admin.ModelAdmin):
    list_display = ['character', 'media_type', 'content_type', 'style_used', 'resolution', 'duration', 'is_public', 'created_at']
    list_filter = ['media_type', 'content_type', 'style_used', 'is_public', 'created_at']
    search_fields = ['character__name', 'prompt_used']
    readonly_fields = ['id', 'created_at', 'file_size']
    
    fieldsets = (
        ('Basic Info', {
            'fields': ('character', 'media_type', 'content_type', 'is_public')
        }),
        ('Media Files', {
            'fields': ('image', 'video', 'image_url', 'video_url', 'file_size')
        }),
        ('Generation Details', {
            'fields': ('prompt_used', 'negative_prompt', 'style_used', 'resolution', 'seed')
        }),
        ('Video Settings', {
            'fields': ('duration', 'fps', 'motion_strength', 'camera_movement'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('id', 'created_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(GenerationQueue)
class GenerationQueueAdmin(admin.ModelAdmin):
    list_display = ['character', 'request_type', 'status', 'progress_percentage', 'duration', 'created_at', 'server_used']
    list_filter = ['request_type', 'status', 'style', 'created_at']
    search_fields = ['character__name', 'prompt', 'creator__username']
    readonly_fields = ['id', 'created_at', 'estimated_completion_time']
    
    fieldsets = (
        ('Request Info', {
            'fields': ('character', 'creator', 'request_type', 'prompt', 'negative_prompt')
        }),
        ('Media Settings', {
            'fields': ('style', 'resolution', 'source_image')
        }),
        ('Video Settings', {
            'fields': ('duration', 'fps', 'motion_strength', 'camera_movement'),
            'classes': ('collapse',)
        }),
        ('Status', {
            'fields': ('status', 'progress_percentage', 'current_step', 'total_steps', 'server_used')
        }),
        ('Result', {
            'fields': ('result_image', 'error_message')
        }),
        ('Timing', {
            'fields': ('created_at', 'started_at', 'completed_at', 'estimated_completion_time'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ComfyUIServer)
class ComfyUIServerAdmin(admin.ModelAdmin):
    list_display = ['name', 'url', 'is_active', 'is_online', 'supports_video_gen', 'current_queue_size', 'get_load_percentage', 'last_ping']
    list_filter = ['is_active', 'is_online', 'supports_character_gen', 'supports_face_swap', 'supports_video_gen']
    search_fields = ['name', 'url']
    readonly_fields = ['id', 'created_at', 'get_load_percentage']
    
    fieldsets = (
        ('Basic Info', {
            'fields': ('name', 'url', 'is_active', 'is_online')
        }),
        ('Authentication', {
            'fields': ('auth_method', 'auth_token')
        }),
        ('Image Capabilities', {
            'fields': ('supports_character_gen', 'supports_face_swap', 'supports_style_transfer')
        }),
        ('Video Capabilities', {
            'fields': ('supports_video_gen', 'supports_motion_video', 'supports_dance_video', 'supports_talking_head', 'supports_image_to_video')
        }),
        ('Performance', {
            'fields': ('avg_generation_time', 'current_queue_size', 'max_queue_size', 'get_load_percentage')
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'last_ping'),
            'classes': ('collapse',)
        }),
    )


@admin.register(GenerationStyle)
class GenerationStyleAdmin(admin.ModelAdmin):
    list_display = ['name', 'recommended_steps', 'recommended_cfg', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    
    fieldsets = (
        ('Basic Info', {
            'fields': ('name', 'description', 'is_active')
        }),
        ('Prompts', {
            'fields': ('base_prompt', 'negative_prompt')
        }),
        ('Technical Settings', {
            'fields': ('recommended_steps', 'recommended_cfg', 'recommended_sampler')
        }),
    )


@admin.register(VideoSettings)
class VideoSettingsAdmin(admin.ModelAdmin):
    list_display = ['name', 'default_duration', 'default_fps', 'default_resolution', 'default_motion_strength', 'is_active']
    list_filter = ['is_active', 'default_fps', 'default_resolution']
    search_fields = ['name', 'description']
    
    fieldsets = (
        ('Basic Info', {
            'fields': ('name', 'description', 'is_active')
        }),
        ('Video Parameters', {
            'fields': ('default_duration', 'default_fps', 'default_resolution')
        }),
        ('Motion Settings', {
            'fields': ('default_motion_strength', 'default_camera_movement')
        }),
        ('Quality Settings', {
            'fields': ('recommended_steps', 'recommended_cfg')
        }),
        ('Technical Settings', {
            'fields': ('noise_schedule', 'motion_bucket_id')
        }),
    )


@admin.register(UserPreferences)
class UserPreferencesAdmin(admin.ModelAdmin):
    list_display = ['user', 'default_style', 'default_resolution', 'enable_nsfw_filter', 'notify_on_completion']
    list_filter = ['default_resolution', 'enable_nsfw_filter', 'enable_quality_filter', 'notify_on_completion']
    search_fields = ['user__username']


# =============================================================================
# AI CHAT ADMIN
# =============================================================================

@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    list_display = ['user', 'character', 'session_name', 'is_active', 'total_messages', 'created_at', 'last_message_at']
    list_filter = ['is_active', 'created_at', 'character__personality_type']
    search_fields = ['user__username', 'character__name', 'session_name']
    readonly_fields = ['id', 'total_messages', 'created_at', 'last_message_at']
    
    fieldsets = (
        ('Session Info', {
            'fields': ('user', 'character', 'session_name', 'is_active')
        }),
        ('Chat Settings', {
            'fields': ('temperature', 'max_tokens')
        }),
        ('Statistics', {
            'fields': ('total_messages', 'created_at', 'last_message_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ['session', 'sender_type', 'message_preview', 'model_used', 'tokens_used', 'created_at']
    list_filter = ['sender_type', 'model_used', 'created_at', 'is_edited']
    search_fields = ['session__user__username', 'session__character__name', 'message_text']
    readonly_fields = ['id', 'created_at']
    
    def message_preview(self, obj):
        return obj.message_text[:50] + "..." if len(obj.message_text) > 50 else obj.message_text
    message_preview.short_description = 'Message Preview'


# =============================================================================
# MARKETPLACE ADMIN
# =============================================================================

@admin.register(ContentPack)
class ContentPackAdmin(admin.ModelAdmin):
    list_display = ['title', 'creator', 'character', 'price', 'content_rating', 'is_published', 'total_sales', 'rating_average', 'created_at']
    list_filter = ['is_published', 'is_featured', 'content_rating', 'created_at']
    search_fields = ['title', 'description', 'creator__username', 'character__name', 'tags']
    readonly_fields = ['id', 'total_sales', 'total_revenue', 'rating_average', 'rating_count', 'view_count', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Info', {
            'fields': ('title', 'description', 'character', 'creator', 'tags')
        }),
        ('Pricing', {
            'fields': ('price', 'discount_price')
        }),
        ('Content Info', {
            'fields': ('image_count', 'video_count', 'total_file_size', 'content_rating')
        }),
        ('Publishing', {
            'fields': ('is_published', 'is_featured')
        }),
        ('Statistics', {
            'fields': ('total_sales', 'total_revenue', 'rating_average', 'rating_count', 'view_count'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    list_display = ['buyer', 'content_pack', 'price_paid', 'status', 'payment_method', 'download_count', 'created_at']
    list_filter = ['status', 'payment_method', 'created_at']
    search_fields = ['buyer__username', 'content_pack__title', 'transaction_id']
    readonly_fields = ['id', 'created_at']
    
    fieldsets = (
        ('Purchase Info', {
            'fields': ('buyer', 'content_pack', 'price_paid', 'status')
        }),
        ('Payment Details', {
            'fields': ('payment_method', 'transaction_id')
        }),
        ('Access Control', {
            'fields': ('download_count', 'max_downloads', 'access_expires_at')
        }),
        ('Metadata', {
            'fields': ('id', 'created_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['reviewer', 'content_pack', 'rating', 'title', 'is_approved', 'is_helpful_count', 'created_at']
    list_filter = ['rating', 'is_approved', 'created_at']
    search_fields = ['reviewer__username', 'content_pack__title', 'title', 'review_text']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Review Info', {
            'fields': ('reviewer', 'content_pack', 'purchase', 'rating')
        }),
        ('Review Content', {
            'fields': ('title', 'review_text')
        }),
        ('Moderation', {
            'fields': ('is_approved', 'is_helpful_count')
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(CreatorProfile)
class CreatorProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'display_name', 'is_verified', 'total_characters', 'total_content_packs', 'total_sales', 'total_earnings']
    list_filter = ['is_verified', 'is_accepting_commissions', 'created_at']
    search_fields = ['user__username', 'display_name', 'bio']
    readonly_fields = ['total_characters', 'total_content_packs', 'total_sales', 'total_earnings', 'follower_count', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Profile Info', {
            'fields': ('user', 'display_name', 'bio', 'avatar')
        }),
        ('Social Links', {
            'fields': ('website_url', 'twitter_url', 'instagram_url')
        }),
        ('Creator Settings', {
            'fields': ('is_verified', 'is_accepting_commissions', 'commission_rate')
        }),
        ('Statistics', {
            'fields': ('total_characters', 'total_content_packs', 'total_sales', 'total_earnings', 'follower_count'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
