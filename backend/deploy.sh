#!/bin/bash
# Deploy script for ApplyRight Backend on Hostinger

set -e

echo "Starting ApplyRight Backend deployment..."

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Run database migrations
echo "Initializing database..."
python -c "from app.database import init_db; from app.models import Base; from app.core.config import settings; from sqlalchemy import create_engine; engine = create_engine(settings.DATABASE_URL); Base.metadata.create_all(bind=engine); print('Database initialized successfully')"

# Collect static files if needed (for admin panels, etc.)
# python manage.py collectstatic --noinput

# Restart the application using supervisor or systemd
echo "Restarting application..."
# For Hostinger with supervisor:
# supervisorctl restart applyright

# Or if using systemd:
# systemctl --user restart applyright

# Or if using direct gunicorn:
# pkill -f gunicorn || true
# gunicorn app.main:app -c gunicorn_config.py --daemon

echo "Deployment completed successfully!"
echo "API is available at: https://your-domain.com"
