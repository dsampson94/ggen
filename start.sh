#!/bin/bash
# Railway startup script with proper settings

echo "🚀 Starting GGen API on Railway"
echo "================================"

# Force production settings
export DJANGO_SETTINGS_MODULE=ggen.production_settings
export PYTHONUNBUFFERED=1

echo "Settings module: $DJANGO_SETTINGS_MODULE"
echo "Python version: $(python --version)"
echo "Django version: $(python -c 'import django; print(django.get_version())')"

# Run migrations
echo ""
echo "📦 Running migrations..."
python manage.py migrate --noinput

# Check if migrations succeeded
if [ $? -eq 0 ]; then
    echo "✅ Migrations completed successfully"
else
    echo "❌ Migrations failed!"
    exit 1
fi

# Start Gunicorn
echo ""
echo "🌐 Starting Gunicorn server..."
exec gunicorn ggen.wsgi:application \
    --bind 0.0.0.0:$PORT \
    --workers 2 \
    --timeout 120 \
    --access-logfile - \
    --error-logfile - \
    --log-level info
