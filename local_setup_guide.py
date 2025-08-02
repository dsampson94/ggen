#!/usr/bin/env python
"""
Local Development Setup Guide
=============================
Complete guide for running VGirl Platform locally
"""

print("""
🏠 LOCAL DEVELOPMENT SETUP
==========================

STEP 1: Install Dependencies
---------------------------
# Create virtual environment
python -m venv venv
venv\\Scripts\\activate  # Windows
# or: source venv/bin/activate  # Linux/Mac

# Install packages
pip install -r requirements.txt

STEP 2: Database Setup
---------------------
# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

STEP 3: Setup Platform
---------------------
# Initialize platform with demo data
python manage.py setup_platform --create-admin

STEP 4: Start Services
---------------------
# Option A: All-in-one (recommended for dev)
python start_platform.py --dev

# Option B: Manual start
# Terminal 1: Redis (if you have it installed)
redis-server

# Terminal 2: Celery worker
celery -A ggen worker --loglevel=info

# Terminal 3: Django server
python manage.py runserver

STEP 5: Access Platform
----------------------
🌐 Main Site: http://localhost:8000
📊 Admin Panel: http://localhost:8000/admin
📖 API Docs: http://localhost:8000/api/docs/
🔌 API Endpoints: http://localhost:8000/api/

📱 TEST THE PLATFORM:
- Create characters via admin or API
- Test chat system with WebSocket
- Try content generation (requires ComfyUI)
- Browse marketplace features
""")
