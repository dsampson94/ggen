@echo off
echo ================================================
echo   GGen Character Generation API - Local Setup
echo ================================================
echo.

echo 📦 Installing Python dependencies...
pip install -r requirements.txt

echo.
echo 🗃️  Setting up database...
python manage.py makemigrations
python manage.py migrate

echo.
echo 🔧 Setting up initial data...
python manage.py setup_initial_data

echo.
echo 👤 Creating admin user (if needed)...
echo If prompted, create your admin account:
python manage.py createsuperuser --skip-checks

echo.
echo 📁 Creating media directories...
mkdir media 2>nul
mkdir media\character_images 2>nul
mkdir static 2>nul

echo.
echo ================================================
echo   🎉 SETUP COMPLETE! 
echo ================================================
echo.
echo 📋 Next steps:
echo 1. Start server: python manage.py runserver
echo 2. Visit: http://localhost:8000/
echo 3. Admin: http://localhost:8000/admin/
echo.
echo 💡 Note: Image generation requires ComfyUI setup
echo    For now, you can test all API endpoints
echo.
pause
