from django.urls import re_path
from . import consumers

# WebSocket URL patterns
websocket_urlpatterns = [
    re_path(r'^ws/character_gen/', consumers.CharacterGenConsumer.as_asgi()),
    re_path(r'^ws/backend/', consumers.BackendConsumer.as_asgi()),
    re_path(r'^ws/chat/(?P<session_id>[0-9a-f-]+)/$', consumers.ChatConsumer.as_asgi()),
]
