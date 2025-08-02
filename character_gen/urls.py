from django.urls import path, include
from . import views

app_name = 'character_gen'

urlpatterns = [
    # Authentication and user info
    path('whoami/', views.whoami, name='whoami'),
    
    # Character management
    path('characters/', views.list_characters, name='list_characters'),
    path('characters/create/', views.create_character, name='create_character'),
    path('characters/<uuid:character_id>/', views.character_detail, name='character_detail'),
    path('characters/<uuid:character_id>/update/', views.update_character, name='update_character'),
    path('characters/<uuid:character_id>/delete/', views.delete_character, name='delete_character'),
    
    # Character images
    path('characters/<uuid:character_id>/images/', views.list_character_images, name='list_character_images'),
    path('characters/<uuid:character_id>/images/upload/', views.upload_character_image, name='upload_character_image'),
    
    # Generation requests
    path('generate/', views.generate_character_image, name='generate_character_image'),
    path('generate/video/', views.generate_character_video, name='generate_character_video'),
    path('generate/image-to-video/', views.image_to_video_request, name='image_to_video_request'),
    path('generate/dance/', views.dance_video_request, name='dance_video_request'),
    path('generate/talking-head/', views.talking_head_request, name='talking_head_request'),
    path('face-swap/', views.face_swap_request, name='face_swap_request'),
    
    # Queue and status
    path('queue/', views.generation_queue_status, name='generation_queue_status'),
    path('queue/<uuid:request_id>/', views.generation_request_status, name='generation_request_status'),
    
    # System info
    path('styles/', views.list_generation_styles, name='list_generation_styles'),
    path('video-settings/', views.list_video_settings, name='list_video_settings'),
    path('servers/status/', views.server_status, name='server_status'),
    
    # =============================================================================
    # AI CHAT ENDPOINTS
    # =============================================================================
    
    # Chat sessions
    path('chat/sessions/', views.list_chat_sessions, name='list_chat_sessions'),
    path('chat/sessions/create/', views.create_chat_session, name='create_chat_session'),
    path('chat/sessions/<uuid:session_id>/messages/', views.get_chat_history, name='get_chat_history'),
    path('chat/sessions/<uuid:session_id>/send/', views.send_chat_message, name='send_chat_message'),
    
    # =============================================================================
    # MARKETPLACE ENDPOINTS
    # =============================================================================
    
    # Content packs
    path('marketplace/', views.browse_marketplace, name='browse_marketplace'),
    path('marketplace/packs/create/', views.create_content_pack, name='create_content_pack'),
    path('marketplace/packs/<uuid:pack_id>/purchase/', views.purchase_content_pack, name='purchase_content_pack'),
    path('marketplace/packs/<uuid:pack_id>/review/', views.create_review, name='create_review'),
    
    # User purchases and reviews
    path('my/purchases/', views.my_purchases, name='my_purchases'),
    path('my/creator-stats/', views.my_creator_stats, name='my_creator_stats'),
    
    # Creator profiles
    path('creators/<str:username>/', views.get_creator_profile, name='get_creator_profile'),
]
