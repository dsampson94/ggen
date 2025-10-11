from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import uuid
from datetime import datetime, timedelta


class Character(models.Model):
    """Main character model for storing character information"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    creator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='characters')
    
    # Character attributes
    age = models.IntegerField(null=True, blank=True)
    hair_color = models.CharField(max_length=100, blank=True)
    eye_color = models.CharField(max_length=100, blank=True)
    height = models.CharField(max_length=50, blank=True)
    body_type = models.CharField(max_length=100, blank=True)
    
    # Style preferences
    preferred_style = models.CharField(max_length=100, default='photorealistic')
    clothing_style = models.CharField(max_length=100, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    # Training status
    is_trained = models.BooleanField(default=False)
    training_status = models.CharField(
        max_length=50,
        choices=[
            ('pending', 'Pending'),
            ('training', 'Training'),
            ('completed', 'Completed'),
            ('failed', 'Failed'),
        ],
        default='pending'
    )
    
    def __str__(self):
        return f"{self.name} ({self.creator.username})"
    
    class Meta:
        ordering = ['-created_at']


class CharacterImage(models.Model):
    """Images associated with characters - both reference and generated"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    character = models.ForeignKey(Character, on_delete=models.CASCADE, related_name='images')
    
    # Image info
    image = models.ImageField(upload_to='character_images/')
    image_url = models.URLField(blank=True)  # For S3 or external storage
    
    # Image type
    image_type = models.CharField(
        max_length=50,
        choices=[
            ('reference', 'Reference Image'),
            ('generated', 'Generated Image'),
            ('face_swap', 'Face Swap Result'),
            ('training', 'Training Data'),
        ],
        default='reference'
    )
    
    # Generation info
    prompt_used = models.TextField(blank=True)
    negative_prompt = models.TextField(blank=True)
    style_used = models.CharField(max_length=100, blank=True)
    resolution = models.CharField(max_length=20, blank=True)
    seed = models.BigIntegerField(null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    is_public = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.character.name} - {self.image_type} - {self.created_at}"
    
    class Meta:
        ordering = ['-created_at']


class GenerationQueue(models.Model):
    """Queue for image generation requests"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    character = models.ForeignKey(Character, on_delete=models.CASCADE, related_name='generation_requests')
    creator = models.ForeignKey(User, on_delete=models.CASCADE)
    
    # Request details
    request_type = models.CharField(
        max_length=50,
        choices=[
            ('character_gen', 'Character Generation'),
            ('face_swap', 'Face Swap'),
            ('style_transfer', 'Style Transfer'),
            ('outfit_change', 'Outfit Change'),
            ('pose_change', 'Pose Change'),
        ],
        default='character_gen'
    )
    
    prompt = models.TextField()
    negative_prompt = models.TextField(blank=True)
    style = models.CharField(max_length=100, default='photorealistic')
    resolution = models.CharField(max_length=20, default='1024x1024')
    
    # Queue status
    status = models.CharField(
        max_length=50,
        choices=[
            ('pending', 'Pending'),
            ('processing', 'Processing'),
            ('completed', 'Completed'),
            ('failed', 'Failed'),
        ],
        default='pending'
    )
    
    # Progress tracking
    progress_percentage = models.IntegerField(default=0)
    current_step = models.CharField(max_length=100, blank=True)
    total_steps = models.IntegerField(default=50)
    
    # Result
    result_image = models.ForeignKey(CharacterImage, on_delete=models.SET_NULL, null=True, blank=True)
    error_message = models.TextField(blank=True)
    
    # Timing
    created_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # Server info
    server_used = models.CharField(max_length=255, blank=True)
    
    def __str__(self):
        return f"{self.character.name} - {self.request_type} - {self.status}"
    
    @property
    def estimated_completion_time(self):
        if self.started_at and self.progress_percentage > 0:
            elapsed = timezone.now() - self.started_at
            estimated_total = elapsed * (100 / self.progress_percentage)
            return self.started_at + estimated_total
        return None
    
    class Meta:
        ordering = ['-created_at']


class ComfyUIServer(models.Model):
    """ComfyUI server instances for processing"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    url = models.URLField()
    
    # Authentication
    auth_token = models.CharField(max_length=1000, blank=True)
    auth_method = models.CharField(
        max_length=50,
        choices=[
            ('none', 'No Authentication'),
            ('token', 'Token Based'),
            ('cookie', 'Cookie Based'),
        ],
        default='none'
    )
    
    # Server status
    is_active = models.BooleanField(default=True)
    is_online = models.BooleanField(default=False)
    last_ping = models.DateTimeField(null=True, blank=True)
    
    # Capabilities
    supports_character_gen = models.BooleanField(default=True)
    supports_face_swap = models.BooleanField(default=False)
    supports_style_transfer = models.BooleanField(default=False)
    
    # Performance
    avg_generation_time = models.IntegerField(default=60)  # seconds
    current_queue_size = models.IntegerField(default=0)
    max_queue_size = models.IntegerField(default=10)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name} ({'Online' if self.is_online else 'Offline'})"
    
    def get_load_percentage(self):
        if self.max_queue_size == 0:
            return 0
        return (self.current_queue_size / self.max_queue_size) * 100
    
    class Meta:
        ordering = ['name']


class GenerationStyle(models.Model):
    """Predefined generation styles"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField()
    
    # Style parameters
    base_prompt = models.TextField(help_text="Base prompt for this style")
    negative_prompt = models.TextField(blank=True)
    
    # Technical settings
    recommended_steps = models.IntegerField(default=50)
    recommended_cfg = models.FloatField(default=7.0)
    recommended_sampler = models.CharField(max_length=50, default='DPM++ 2M Karras')
    
    # Metadata
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name


class UserPreferences(models.Model):
    """User preferences for generation"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='generation_preferences')
    
    # Default settings
    default_style = models.ForeignKey(GenerationStyle, on_delete=models.SET_NULL, null=True, blank=True)
    default_resolution = models.CharField(max_length=20, default='1024x1024')
    
    # Content filters
    enable_nsfw_filter = models.BooleanField(default=True)
    enable_quality_filter = models.BooleanField(default=True)
    
    # Notification preferences
    notify_on_completion = models.BooleanField(default=True)
    notify_on_failure = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username} preferences"
