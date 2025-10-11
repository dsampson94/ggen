from django.contrib import admin
from .models import (
    Character, CharacterImage, GenerationQueue, 
    ComfyUIServer, GenerationStyle, UserPreferences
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
    list_display = ['character', 'image_type', 'style_used', 'resolution', 'is_public', 'created_at']
    list_filter = ['image_type', 'style_used', 'is_public', 'created_at']
    search_fields = ['character__name', 'prompt_used']
    readonly_fields = ['id', 'created_at']
    
    fieldsets = (
        ('Basic Info', {
            'fields': ('character', 'image', 'image_url', 'image_type', 'is_public')
        }),
        ('Generation Details', {
            'fields': ('prompt_used', 'negative_prompt', 'style_used', 'resolution', 'seed')
        }),
        ('Metadata', {
            'fields': ('id', 'created_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(GenerationQueue)
class GenerationQueueAdmin(admin.ModelAdmin):
    list_display = ['character', 'request_type', 'status', 'progress_percentage', 'created_at', 'server_used']
    list_filter = ['request_type', 'status', 'style', 'created_at']
    search_fields = ['character__name', 'prompt', 'creator__username']
    readonly_fields = ['id', 'created_at', 'estimated_completion_time']
    
    fieldsets = (
        ('Request Info', {
            'fields': ('character', 'creator', 'request_type', 'prompt', 'negative_prompt')
        }),
        ('Settings', {
            'fields': ('style', 'resolution')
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
    list_display = ['name', 'url', 'is_active', 'is_online', 'current_queue_size', 'get_load_percentage', 'last_ping']
    list_filter = ['is_active', 'is_online', 'supports_character_gen', 'supports_face_swap']
    search_fields = ['name', 'url']
    readonly_fields = ['id', 'created_at', 'get_load_percentage']
    
    fieldsets = (
        ('Basic Info', {
            'fields': ('name', 'url', 'is_active', 'is_online')
        }),
        ('Authentication', {
            'fields': ('auth_method', 'auth_token')
        }),
        ('Capabilities', {
            'fields': ('supports_character_gen', 'supports_face_swap', 'supports_style_transfer')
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


@admin.register(UserPreferences)
class UserPreferencesAdmin(admin.ModelAdmin):
    list_display = ['user', 'default_style', 'default_resolution', 'enable_nsfw_filter', 'notify_on_completion']
    list_filter = ['default_resolution', 'enable_nsfw_filter', 'enable_quality_filter', 'notify_on_completion']
    search_fields = ['user__username']
