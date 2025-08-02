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
    
    # AI Personality for Chat
    personality_type = models.CharField(
        max_length=50,
        choices=[
            ('friendly', 'Friendly & Outgoing'),
            ('shy', 'Shy & Reserved'),
            ('flirty', 'Flirty & Playful'),
            ('intellectual', 'Smart & Intellectual'),
            ('romantic', 'Romantic & Sweet'),
            ('confident', 'Confident & Bold'),
            ('mysterious', 'Mysterious & Enigmatic'),
            ('custom', 'Custom Personality'),
        ],
        default='friendly'
    )
    personality_description = models.TextField(blank=True, help_text="Custom personality traits and behavior")
    chat_intro_message = models.TextField(blank=True, help_text="First message when starting a chat")
    
    # Marketplace settings
    is_public = models.BooleanField(default=False, help_text="Available in public marketplace")
    is_for_sale = models.BooleanField(default=False, help_text="Can be purchased by others")
    base_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, help_text="Base price for character content")
    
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
    
    # Stats for marketplace
    total_downloads = models.IntegerField(default=0)
    total_revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    rating_average = models.FloatField(default=0.0)
    rating_count = models.IntegerField(default=0)
    
    def __str__(self):
        return f"{self.name} ({self.creator.username})"
    
    class Meta:
        ordering = ['-created_at']


class CharacterImage(models.Model):
    """Images and videos associated with characters - both reference and generated"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    character = models.ForeignKey(Character, on_delete=models.CASCADE, related_name='images')
    
    # Media info
    image = models.ImageField(upload_to='character_images/', null=True, blank=True)
    video = models.FileField(upload_to='character_videos/', null=True, blank=True)
    image_url = models.URLField(blank=True)  # For S3 or external storage
    video_url = models.URLField(blank=True)  # For S3 or external video storage
    
    # Media type
    media_type = models.CharField(
        max_length=50,
        choices=[
            ('image', 'Image'),
            ('video', 'Video'),
            ('gif', 'Animated GIF'),
        ],
        default='image'
    )
    
    # Content type
    content_type = models.CharField(
        max_length=50,
        choices=[
            ('reference', 'Reference Media'),
            ('generated_image', 'Generated Image'),
            ('generated_video', 'Generated Video'),
            ('face_swap', 'Face Swap Result'),
            ('training', 'Training Data'),
            ('motion_video', 'Motion Video'),
            ('dance_video', 'Dance Video'),
            ('talking_head', 'Talking Head Video'),
        ],
        default='reference'
    )
    
    # Generation info
    prompt_used = models.TextField(blank=True)
    negative_prompt = models.TextField(blank=True)
    style_used = models.CharField(max_length=100, blank=True)
    resolution = models.CharField(max_length=20, blank=True)
    duration = models.FloatField(null=True, blank=True, help_text="Video duration in seconds")
    fps = models.IntegerField(null=True, blank=True, help_text="Frames per second for video")
    seed = models.BigIntegerField(null=True, blank=True)
    
    # Video-specific settings
    motion_strength = models.FloatField(null=True, blank=True, help_text="Motion intensity for video generation")
    camera_movement = models.CharField(max_length=100, blank=True, help_text="Camera movement type")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    is_public = models.BooleanField(default=False)
    file_size = models.BigIntegerField(null=True, blank=True, help_text="File size in bytes")
    
    def __str__(self):
        return f"{self.character.name} - {self.content_type} - {self.created_at}"
    
    @property
    def is_video(self):
        return self.media_type in ['video', 'gif']
    
    @property
    def file_url(self):
        """Get the appropriate file URL based on media type"""
        if self.media_type == 'video':
            return self.video_url or (self.video.url if self.video else None)
        else:
            return self.image_url or (self.image.url if self.image else None)
    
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
            ('video_gen', 'Video Generation'),
            ('motion_video', 'Motion Video'),
            ('dance_video', 'Dance Video'),
            ('talking_head', 'Talking Head Video'),
            ('image_to_video', 'Image to Video'),
            ('video_style_transfer', 'Video Style Transfer'),
        ],
        default='character_gen'
    )
    
    prompt = models.TextField()
    negative_prompt = models.TextField(blank=True)
    style = models.CharField(max_length=100, default='photorealistic')
    resolution = models.CharField(max_length=20, default='1024x1024')
    
    # Video-specific settings
    duration = models.FloatField(null=True, blank=True, default=3.0, help_text="Video duration in seconds")
    fps = models.IntegerField(null=True, blank=True, default=24, help_text="Frames per second")
    motion_strength = models.FloatField(null=True, blank=True, default=0.7, help_text="Motion intensity (0.0-1.0)")
    camera_movement = models.CharField(
        max_length=50, 
        blank=True,
        choices=[
            ('static', 'Static Camera'),
            ('zoom_in', 'Zoom In'),
            ('zoom_out', 'Zoom Out'),
            ('pan_left', 'Pan Left'),
            ('pan_right', 'Pan Right'),
            ('tilt_up', 'Tilt Up'),
            ('tilt_down', 'Tilt Down'),
            ('orbit', 'Orbit Around'),
            ('dolly', 'Dolly Movement'),
        ],
        default='static'
    )
    
    # Source media for video generation
    source_image = models.ForeignKey(
        'CharacterImage', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='video_generations',
        help_text="Source image for image-to-video generation"
    )
    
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
    supports_video_gen = models.BooleanField(default=False)
    supports_motion_video = models.BooleanField(default=False)
    supports_dance_video = models.BooleanField(default=False)
    supports_talking_head = models.BooleanField(default=False)
    supports_image_to_video = models.BooleanField(default=False)
    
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


class VideoSettings(models.Model):
    """Video generation settings and presets"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField()
    
    # Video parameters
    default_duration = models.FloatField(default=3.0, help_text="Default duration in seconds")
    default_fps = models.IntegerField(default=24, help_text="Default frames per second")
    default_resolution = models.CharField(max_length=20, default='1024x576')
    
    # Motion settings
    default_motion_strength = models.FloatField(default=0.7, help_text="Default motion intensity")
    default_camera_movement = models.CharField(max_length=50, default='static')
    
    # Quality settings
    recommended_steps = models.IntegerField(default=25, help_text="Recommended inference steps for video")
    recommended_cfg = models.FloatField(default=7.0, help_text="Recommended CFG scale for video")
    
    # Technical settings
    noise_schedule = models.CharField(max_length=50, default='linear')
    motion_bucket_id = models.IntegerField(default=127, help_text="Motion bucket for Stable Video Diffusion")
    
    # Metadata
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name} ({self.default_duration}s, {self.default_fps}fps)"
    
    class Meta:
        ordering = ['name']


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


# =============================================================================
# AI CHAT MODELS
# =============================================================================

class ChatSession(models.Model):
    """Chat sessions between users and AI characters"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chat_sessions')
    character = models.ForeignKey(Character, on_delete=models.CASCADE, related_name='chat_sessions')
    
    # Session info
    session_name = models.CharField(max_length=255, blank=True)
    is_active = models.BooleanField(default=True)
    
    # Chat settings
    temperature = models.FloatField(default=0.7, help_text="AI creativity level (0.0-1.0)")
    max_tokens = models.IntegerField(default=150, help_text="Max response length")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    last_message_at = models.DateTimeField(auto_now=True)
    total_messages = models.IntegerField(default=0)
    
    def __str__(self):
        return f"{self.user.username} chatting with {self.character.name}"
    
    class Meta:
        ordering = ['-last_message_at']


class ChatMessage(models.Model):
    """Individual chat messages"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name='messages')
    
    # Message content
    sender_type = models.CharField(
        max_length=20,
        choices=[
            ('user', 'User'),
            ('character', 'AI Character'),
            ('system', 'System'),
        ]
    )
    message_text = models.TextField()
    
    # AI generation info
    model_used = models.CharField(max_length=100, blank=True)
    tokens_used = models.IntegerField(null=True, blank=True)
    generation_time = models.FloatField(null=True, blank=True, help_text="Response time in seconds")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    is_edited = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.sender_type}: {self.message_text[:50]}..."
    
    class Meta:
        ordering = ['created_at']


# =============================================================================
# MARKETPLACE MODELS
# =============================================================================

class ContentPack(models.Model):
    """Packages of character content for sale"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    character = models.ForeignKey(Character, on_delete=models.CASCADE, related_name='content_packs')
    creator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='content_packs')
    
    # Pack info
    title = models.CharField(max_length=255)
    description = models.TextField()
    tags = models.CharField(max_length=500, blank=True, help_text="Comma-separated tags")
    
    # Pricing
    price = models.DecimalField(max_digits=10, decimal_places=2)
    discount_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Content included
    image_count = models.IntegerField(default=0)
    video_count = models.IntegerField(default=0)
    total_file_size = models.BigIntegerField(default=0, help_text="Total size in bytes")
    
    # Status
    is_published = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)
    content_rating = models.CharField(
        max_length=20,
        choices=[
            ('safe', 'Safe for Work'),
            ('suggestive', 'Suggestive'),
            ('mature', 'Mature Content'),
        ],
        default='safe'
    )
    
    # Stats
    total_sales = models.IntegerField(default=0)
    total_revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    rating_average = models.FloatField(default=0.0)
    rating_count = models.IntegerField(default=0)
    view_count = models.IntegerField(default=0)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.title} by {self.creator.username}"
    
    class Meta:
        ordering = ['-created_at']


class Purchase(models.Model):
    """User purchases of content packs"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    buyer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='purchases')
    content_pack = models.ForeignKey(ContentPack, on_delete=models.CASCADE, related_name='purchases')
    
    # Purchase info
    price_paid = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=50, blank=True)
    transaction_id = models.CharField(max_length=255, blank=True)
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending Payment'),
            ('completed', 'Completed'),
            ('refunded', 'Refunded'),
            ('failed', 'Failed'),
        ],
        default='pending'
    )
    
    # Access
    download_count = models.IntegerField(default=0)
    max_downloads = models.IntegerField(default=10)
    access_expires_at = models.DateTimeField(null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.buyer.username} purchased {self.content_pack.title}"
    
    class Meta:
        ordering = ['-created_at']


class Review(models.Model):
    """User reviews of content packs"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    reviewer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    content_pack = models.ForeignKey(ContentPack, on_delete=models.CASCADE, related_name='reviews')
    purchase = models.ForeignKey(Purchase, on_delete=models.CASCADE, related_name='review')
    
    # Review content
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])  # 1-5 stars
    title = models.CharField(max_length=255)
    review_text = models.TextField()
    
    # Moderation
    is_approved = models.BooleanField(default=True)
    is_helpful_count = models.IntegerField(default=0)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.rating}⭐ review by {self.reviewer.username}"
    
    class Meta:
        ordering = ['-created_at']
        unique_together = ['reviewer', 'content_pack']  # One review per user per pack


class CreatorProfile(models.Model):
    """Extended profile for content creators"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='creator_profile')
    
    # Profile info
    display_name = models.CharField(max_length=255, blank=True)
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='creator_avatars/', null=True, blank=True)
    
    # Social links
    website_url = models.URLField(blank=True)
    twitter_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    
    # Creator stats
    total_characters = models.IntegerField(default=0)
    total_content_packs = models.IntegerField(default=0)
    total_sales = models.IntegerField(default=0)
    total_earnings = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    follower_count = models.IntegerField(default=0)
    
    # Settings
    is_verified = models.BooleanField(default=False)
    is_accepting_commissions = models.BooleanField(default=False)
    commission_rate = models.DecimalField(max_digits=6, decimal_places=2, default=0.00)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Creator: {self.display_name or self.user.username}"
    
    class Meta:
        ordering = ['-total_earnings']
