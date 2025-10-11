from django.urls import path, include
from . import views
from . import ai_views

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
    
    # AI Image Generation (Replicate)
    path('characters/<uuid:character_id>/generate-image/', ai_views.generate_image, name='generate_ai_image'),
    path('ai/status/', ai_views.check_ai_status, name='ai_status'),
    
    # Character images
    path('characters/<uuid:character_id>/images/', views.list_character_images, name='list_character_images'),
    path('characters/<uuid:character_id>/images/upload/', views.upload_character_image, name='upload_character_image'),
    
    # Generation requests
    path('generate/', views.generate_character_image, name='generate_character_image'),
    path('face-swap/', views.face_swap_request, name='face_swap_request'),
    
    # Queue and status
    path('queue/', views.generation_queue_status, name='generation_queue_status'),
    path('queue/<uuid:request_id>/', views.generation_request_status, name='generation_request_status'),
    
    # System info
    path('styles/', views.list_generation_styles, name='list_generation_styles'),
    path('servers/status/', views.server_status, name='server_status'),
]
