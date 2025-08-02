# VGirl Platform - AI-Powered Virtual Character System

🌸 **Complete Django Backend API for Virtual Character Generation, AI Chat, and Content Marketplace**

## 🎯 Platform Overview

The VGirl Platform is a comprehensive Django-based backend system designed for creating, managing, and monetizing AI-powered virtual characters. It provides everything needed to build virtual girlfriend apps, character content platforms, and AI interaction services.

### ✨ Key Features

#### 🤖 AI Character System
- **Personality-Driven Characters** with 8 distinct personality types
- **Physical Attribute Management** (appearance, style, preferences)
- **AI Chat Integration** with character-specific responses
- **Real-time WebSocket Communication** for live conversations

#### 🎨 Content Generation Engine
- **Image Generation** via ComfyUI integration
- **Video Generation** (dance videos, talking heads, image-to-video)
- **Multiple Art Styles** (Anime Realistic, Kawaii Cute, Photorealistic)
- **Background Task Processing** with Celery

#### 🛒 Marketplace Platform
- **Content Pack Creation** and sales
- **Creator Profile System** with earnings analytics
- **Purchase & Review System** with ratings
- **Revenue Tracking** and creator payouts

#### 🔧 Technical Infrastructure
- **REST API** with OpenAPI documentation
- **WebSocket Support** for real-time features
- **Queue Management** with progress tracking
- **Scalable Architecture** ready for production

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Redis Server
- PostgreSQL (optional, SQLite included for development)

### 1. Installation
```bash
# Clone and setup
git clone <your-repo>
cd ggen

# Install dependencies
pip install -r requirements.txt

# Setup platform
python manage.py setup_platform --create-admin
```

### 2. Start Services
```bash
# Option A: Use startup script (recommended)
python start_platform.py --dev

# Option B: Manual startup
redis-server                              # Terminal 1
celery -A ggen worker -l info            # Terminal 2
python manage.py runserver               # Terminal 3
```

### 3. Verify Installation
```bash
# Health check
python manage.py health_check

# Create demo data
python demo_vgirl_platform.py
```

### 4. Access Platform
- **API Documentation**: http://localhost:8000/api/docs/
- **Admin Panel**: http://localhost:8000/admin/
- **Default Login**: admin / admin123

🌸 **The VGirl Platform provides everything you need to build the next generation of AI-powered virtual character applications!** 🌸 - Ultimate Girl Generation API

A powerful Django-based API for generating character content and images, inspired by the NORA project architecture. GGen provides comprehensive character generation capabilities with AI-powered image creation, face swapping, and style transfer.

## Features

### Character Management
- **Character Profiles**: Create detailed character profiles with physical attributes, style preferences, and descriptions
- **Reference Images**: Upload and manage reference images for each character
- **Character Training**: Train character-specific models for consistent generation

### Image Generation
- **Text-to-Image**: Generate character images from text descriptions
- **Face Swap**: Swap faces between images while maintaining character consistency
- **Style Transfer**: Apply different artistic styles to character images
- **Inpainting**: Edit specific parts of images while preserving character identity

### Real-time Features
- **WebSocket Support**: Real-time progress updates for generation tasks
- **Queue Management**: Intelligent task queuing and load balancing
- **Server Monitoring**: Monitor ComfyUI server status and performance

### API Features
- **RESTful API**: Comprehensive REST API with OpenAPI documentation
- **JWT Authentication**: Secure authentication with token refresh
- **Swagger UI**: Interactive API documentation
- **Background Tasks**: Celery-powered background processing

## Architecture

```
ggen/
├── ggen/                   # Main Django project
│   ├── settings.py         # Project settings
│   ├── urls.py            # Main URL configuration
│   ├── asgi.py            # ASGI configuration for WebSockets
│   ├── celery.py          # Celery configuration
│   └── jwt_middleware.py  # JWT WebSocket middleware
├── character_gen/         # Main application
│   ├── models.py          # Database models
│   ├── views.py           # API views
│   ├── serializers.py     # DRF serializers
│   ├── urls.py            # App URL patterns
│   ├── admin.py           # Django admin configuration
│   ├── consumers.py       # WebSocket consumers
│   ├── routing.py         # WebSocket routing
│   ├── tasks.py           # Celery background tasks
│   ├── comfyui_workflows.py # ComfyUI workflow templates
│   └── management/        # Management commands
└── requirements.txt       # Python dependencies
```

## Models

### Character
Core character model with physical attributes, style preferences, and training status.

### CharacterImage
Images associated with characters (reference, generated, face swap results).

### GenerationQueue
Queue system for managing image generation requests with progress tracking.

### ComfyUIServer
ComfyUI server management with load balancing and capability tracking.

### GenerationStyle
Predefined generation styles with optimized parameters.

## API Endpoints

### Authentication
- `POST /api/token/` - Obtain JWT token
- `POST /api/token/refresh/` - Refresh JWT token
- `GET /api/whoami/` - Get current user info

### Characters
- `GET /api/characters/` - List user's characters
- `POST /api/characters/create/` - Create new character
- `GET /api/characters/{id}/` - Get character details
- `PUT /api/characters/{id}/update/` - Update character
- `DELETE /api/characters/{id}/delete/` - Delete character

### Images
- `GET /api/characters/{id}/images/` - List character images
- `POST /api/characters/{id}/images/upload/` - Upload reference image

### Generation
- `POST /api/generate/` - Generate character image
- `POST /api/face-swap/` - Request face swap
- `GET /api/queue/` - Get generation queue status
- `GET /api/queue/{id}/` - Get specific request status

### System
- `GET /api/styles/` - List available styles
- `GET /api/servers/status/` - Get server status

## WebSocket Events

### Client Events
- `ping` - Keep connection alive
- `subscribe_to_request` - Subscribe to generation updates
- `unsubscribe_from_request` - Unsubscribe from updates

### Server Events
- `generation_update` - Progress updates
- `generation_complete` - Generation completed
- `generation_error` - Generation failed

## Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd ggen
```

2. **Install Python dependencies**
```bash
pip install -r requirements.txt
```

3. **Set up the database**
```bash
python manage.py makemigrations
python manage.py migrate
```

4. **Create initial data**
```bash
python manage.py setup_initial_data
```

5. **Create superuser account**
```bash
python manage.py createsuperuser
```

6. **Run the development server**
```bash
python manage.py runserver
```

## Configuration

### Environment Variables
Create a `.env` file in the project root:

```env
DEBUG=True
SECRET_KEY=your-secret-key-here
JWT_SHARED_SECRET=your-jwt-secret

# Database (optional - uses SQLite by default)
DATABASE_URL=postgresql://user:password@localhost:5432/ggen

# Redis (for Celery and Channels)
REDIS_URL=redis://localhost:6379

# ComfyUI Server (optional)
COMFYUI_SERVER_URL=http://localhost:8188
```

### ComfyUI Server Setup
1. Install and run ComfyUI server
2. Access Django admin at `http://localhost:8000/admin/`
3. Configure ComfyUI server in the admin panel
4. Set server URL and authentication settings
5. Enable the server by setting `is_active = True`

### Celery Setup
Start Celery worker and beat:
```bash
# Start worker
celery -A ggen worker -l info

# Start beat scheduler (in another terminal)
celery -A ggen beat -l info
```

## Usage Examples

### Create a Character
```python
import requests

# Authenticate
response = requests.post('http://localhost:8000/api/token/', {
    'username': 'your_username',
    'password': 'your_password'
})
token = response.json()['access']

headers = {'Authorization': f'Bearer {token}'}

# Create character
character_data = {
    'name': 'Emma',
    'description': 'Beautiful young woman',
    'age': 25,
    'hair_color': 'blonde',
    'eye_color': 'blue',
    'preferred_style': 'photorealistic'
}

response = requests.post(
    'http://localhost:8000/api/characters/create/',
    json=character_data,
    headers=headers
)
character = response.json()
```

### Generate Character Image
```python
# Generate image
generation_data = {
    'character_id': character['id'],
    'prompt': 'sitting in a coffee shop, warm lighting, casual outfit',
    'style': 'photorealistic',
    'resolution': '1024x1024'
}

response = requests.post(
    'http://localhost:8000/api/generate/',
    json=generation_data,
    headers=headers
)
request_id = response.json()['id']

# Check status
status_response = requests.get(
    f'http://localhost:8000/api/queue/{request_id}/',
    headers=headers
)
print(status_response.json())
```

### WebSocket Connection
```javascript
const ws = new WebSocket('ws://localhost:8000/ws/character_gen/?token=YOUR_JWT_TOKEN');

ws.onmessage = function(event) {
    const data = JSON.parse(event.data);
    console.log('Received:', data);
    
    if (data.type === 'generation_update') {
        console.log(`Progress: ${data.data.progress}%`);
    } else if (data.type === 'generation_complete') {
        console.log('Generation completed:', data.data.image_url);
    }
};

// Subscribe to generation updates
ws.send(JSON.stringify({
    type: 'subscribe_to_request',
    request_id: 'your-request-id'
}));
```

## API Documentation

Access the interactive API documentation at:
- Swagger UI: `http://localhost:8000/`
- ReDoc: `http://localhost:8000/api/schema/redoc/`
- OpenAPI Schema: `http://localhost:8000/api/schema/`

## Admin Interface

Access the Django admin at `http://localhost:8000/admin/` to:
- Manage characters and images
- Monitor generation queue
- Configure ComfyUI servers
- Manage generation styles
- View system statistics

## Deployment

### Production Settings
- Set `DEBUG=False`
- Configure proper database (PostgreSQL recommended)
- Set up Redis for caching and task queue
- Configure static file serving
- Set up proper CORS and security headers

### Docker Deployment
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["gunicorn", "ggen.wsgi:application", "--bind", "0.0.0.0:8000"]
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For questions and support, please open an issue on the GitHub repository.
