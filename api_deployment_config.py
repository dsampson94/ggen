"""
VGirl Platform - API Configuration for Next.js Integration
==========================================================
Production-ready setup for frontend-backend separation
"""

# Additional Django settings for API-first architecture
API_SETTINGS = """
# Add to your settings.py for optimal Next.js integration

# ============================================================================
# API VERSIONING & DOCUMENTATION
# ============================================================================

API_VERSION = 'v1'
API_TITLE = 'VGirl Platform API'
API_DESCRIPTION = 'AI-powered virtual character platform API'

# OpenAPI/Swagger configuration
SPECTACULAR_SETTINGS = {
    'TITLE': API_TITLE,
    'DESCRIPTION': API_DESCRIPTION,
    'VERSION': API_VERSION,
    'SERVE_INCLUDE_SCHEMA': False,
    'COMPONENT_SPLIT_REQUEST': True,
    'COMPONENT_NO_READ_ONLY_REQUIRED': True,
}

# ============================================================================
# PERFORMANCE OPTIMIZATIONS
# ============================================================================

# Database connection pooling for API requests
DATABASES['default']['CONN_MAX_AGE'] = 600  # 10 minutes

# Cache configuration for API responses
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': os.getenv('REDIS_URL', 'redis://127.0.0.1:6379/1'),
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
            'PARSER_CLASS': 'redis.connection.HiredisParser',
            'CONNECTION_POOL_KWARGS': {'max_connections': 50},
        },
        'KEY_PREFIX': 'vgirl_api',
        'TIMEOUT': 300,  # 5 minutes default
    }
}

# API rate limiting
REST_FRAMEWORK_RATE_LIMIT = {
    'ANON_RATE': '100/hour',
    'USER_RATE': '1000/hour',
    'PREMIUM_RATE': '5000/hour',
}

# ============================================================================
# SECURITY ENHANCEMENTS
# ============================================================================

# CSRF exemption for API endpoints (using JWT instead)
CSRF_TRUSTED_ORIGINS = [
    'http://localhost:3000',
    'https://your-frontend-domain.com',
]

# API security headers
SECURE_CROSS_ORIGIN_OPENER_POLICY = 'same-origin-allow-popups'
SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'

# File upload security
FILE_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024  # 10MB
DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024  # 10MB

# ============================================================================
# WEBSOCKET CONFIGURATION
# ============================================================================

CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {
            'hosts': [os.getenv('REDIS_URL', 'redis://127.0.0.1:6379/0')],
            'capacity': 1500,
            'expiry': 10,
        },
    },
}

# WebSocket origins
ALLOWED_WEBSOCKET_ORIGINS = [
    'http://localhost:3000',
    'https://your-frontend-domain.com',
]
"""

PRODUCTION_DEPLOYMENT = """
# ============================================================================
# PRODUCTION DEPLOYMENT CONFIGURATION
# ============================================================================

# Environment-specific settings
if os.getenv('ENVIRONMENT') == 'production':
    # Security settings
    DEBUG = False
    SECURE_SSL_REDIRECT = True
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    
    # CORS for production
    CORS_ALLOW_ALL_ORIGINS = False
    CORS_ALLOWED_ORIGINS = [
        os.getenv('FRONTEND_URL'),
        'https://your-app.vercel.app',
    ]
    
    # Database optimization
    DATABASES['default']['CONN_MAX_AGE'] = 0  # Disable persistent connections
    
    # Logging
    LOGGING = {
        'version': 1,
        'disable_existing_loggers': False,
        'formatters': {
            'verbose': {
                'format': '{levelname} {asctime} {module} {message}',
                'style': '{',
            },
        },
        'handlers': {
            'file': {
                'level': 'INFO',
                'class': 'logging.handlers.RotatingFileHandler',
                'filename': '/var/log/vgirl/api.log',
                'maxBytes': 1024*1024*15,  # 15MB
                'backupCount': 10,
                'formatter': 'verbose',
            },
            'console': {
                'level': 'ERROR',
                'class': 'logging.StreamHandler',
                'formatter': 'verbose',
            },
        },
        'root': {
            'handlers': ['file', 'console'],
            'level': 'INFO',
        },
    }

elif os.getenv('ENVIRONMENT') == 'development':
    # Development settings
    DEBUG = True
    CORS_ALLOW_ALL_ORIGINS = True  # Allow all origins in dev
    
    # Disable some security features for easier development
    SECURE_SSL_REDIRECT = False
    SESSION_COOKIE_SECURE = False
    CSRF_COOKIE_SECURE = False
"""

DOCKER_CONFIGURATION = """
# ============================================================================
# DOCKER DEPLOYMENT FILES
# ============================================================================

# docker-compose.api.yml - API-focused deployment
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DJANGO_SETTINGS_MODULE=ggen.settings
      - DATABASE_URL=postgresql://user:pass@db:5432/vgirl
      - REDIS_URL=redis://redis:6379/0
      - CORS_ALLOWED_ORIGINS=http://localhost:3000,https://your-app.vercel.app
    depends_on:
      - db
      - redis
    volumes:
      - ./media:/app/media
    command: >
      sh -c "python manage.py migrate &&
             python manage.py collectstatic --noinput &&
             gunicorn ggen.wsgi:application --bind 0.0.0.0:8000 --workers 4"

  db:
    image: postgres:15
    environment:
      POSTGRES_DB: vgirl
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data

  celery:
    build: .
    command: celery -A ggen worker --loglevel=info
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/vgirl
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      - db
      - redis
    volumes:
      - ./media:/app/media

volumes:
  postgres_data:
  redis_data:
"""

NGINX_CONFIG = """
# nginx.conf for API backend
upstream django_backend {
    server api:8000;
}

server {
    listen 80;
    server_name api.your-domain.com;
    
    # API endpoints
    location /api/ {
        proxy_pass http://django_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # CORS headers
        add_header Access-Control-Allow-Origin $http_origin always;
        add_header Access-Control-Allow-Methods "GET, POST, PUT, DELETE, OPTIONS" always;
        add_header Access-Control-Allow-Headers "Authorization, Content-Type, Accept" always;
        add_header Access-Control-Allow-Credentials true always;
        
        # Handle preflight requests
        if ($request_method = OPTIONS) {
            return 204;
        }
    }
    
    # WebSocket endpoints
    location /ws/ {
        proxy_pass http://django_backend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    # Static files
    location /static/ {
        alias /app/staticfiles/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
    
    # Media files
    location /media/ {
        alias /app/media/;
        expires 1d;
        add_header Cache-Control "public";
    }
}
"""

print("API Configuration Guide:")
print(API_SETTINGS)
print("\nProduction Settings:")
print(PRODUCTION_DEPLOYMENT)
print("\nDocker Configuration:")
print(DOCKER_CONFIGURATION)
print("\nNginx Configuration:")
print(NGINX_CONFIG)
