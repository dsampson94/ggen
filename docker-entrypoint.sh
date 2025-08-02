#!/bin/bash
# Docker entrypoint script for VGirl Platform

set -e

echo "🌸 Starting VGirl Platform..."

# Wait for database
echo "⏳ Waiting for database..."
while ! python manage.py check --database default; do
  echo "Database is unavailable - sleeping"
  sleep 1
done
echo "✅ Database is ready!"

# Run migrations
echo "🔄 Running database migrations..."
python manage.py migrate --noinput

# Collect static files
echo "📁 Collecting static files..."
python manage.py collectstatic --noinput || true

# Create superuser if it doesn't exist
echo "👤 Setting up admin user..."
python manage.py setup_platform --create-admin || true

# Start the command passed to docker run
echo "🚀 Starting application..."
exec "$@"
