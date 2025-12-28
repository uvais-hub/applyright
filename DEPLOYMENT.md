# ApplyRight Deployment Guide for Hostinger

This guide covers deploying the ApplyRight application to Hostinger.

## Prerequisites

1. Hostinger account with:
   - SSH access (VPS or Cloud hosting)
   - PostgreSQL database
   - Python 3.10+
   - Node.js 18+

2. Domain name configured

3. z.ai API key

## Backend Deployment

### 1. Set up the server

SSH into your Hostinger server:
```bash
ssh user@your-hostinger-server
```

### 2. Install system dependencies

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and pip
sudo apt install python3 python3-pip python3-venv -y

# Install PostgreSQL client
sudo apt install postgresql postgresql-contrib -y

# Install Node.js (for building frontend)
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt install nodejs -y

# Install Nginx
sudo apt install nginx -y
```

### 3. Set up PostgreSQL database

```bash
# Create database and user
sudo -u postgres psql

CREATE DATABASE applyright;
CREATE USER applyright_user WITH ENCRYPTED PASSWORD 'your_secure_password';
GRANT ALL PRIVILEGES ON DATABASE applyright TO applyright_user;
\q
```

### 4. Deploy the backend

```bash
# Create application directory
mkdir -p ~/applyright/backend
cd ~/applyright/backend

# Upload backend files (using git, scp, or sftp)
# Option 1: Git (if your repo is private)
git clone https://github.com/your-username/apply-right.git .

# Option 2: SCP from local
# scp -r /path/to/backend/* user@hostinger:~/applyright/backend/

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Create .env file
cp .env.production .env
nano .env  # Edit with your values
```

### 5. Configure environment variables

Edit `~/applyright/backend/.env`:

```bash
# Database
DATABASE_URL=postgresql://applyright_user:your_secure_password@localhost:5432/applyright

# API Security - Generate with: openssl rand -hex 32
SECRET_KEY=your-generated-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# z.ai API
ZAI_API_KEY=your-zai-api-key
ZAI_BASE_URL=https://api.z.ai/v1

# AI Settings
AI_MODEL=gpt-4o-mini
AI_TEMPERATURE=0.7
AI_MAX_TOKENS=4000

# CORS - Replace with your frontend domain
ALLOWED_ORIGINS=["https://your-domain.com"]

# File Upload
MAX_FILE_SIZE=5242880
```

### 6. Initialize the database

```bash
cd ~/applyright/backend
source venv/bin/activate

# Initialize database tables
python -c "
from app.database import init_db
from app.models import Base
from app.core.config import settings
from sqlalchemy import create_engine
engine = create_engine(settings.DATABASE_URL)
Base.metadata.create_all(bind=engine)
print('Database initialized successfully')
"
```

### 7. Set up Gunicorn systemd service

Create service file:
```bash
sudo nano /etc/systemd/system/applyright.service
```

Add content:
```ini
[Unit]
Description=ApplyRight FastAPI Application
After=network.target postgresql.service

[Service]
Type=notify
User=your-username
Group=www-data
WorkingDirectory=/home/your-username/applyright/backend
Environment="PATH=/home/your-username/applyright/backend/venv/bin"
ExecStart=/home/your-username/applyright/backend/venv/bin/gunicorn app.main:app -c gunicorn_config.py
ExecReload=/bin/kill -s HUP $MAINPID
KillMode=mixed
TimeoutStopSec=5
PrivateTmp=true
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Start and enable the service:
```bash
sudo systemctl daemon-reload
sudo systemctl enable applyright
sudo systemctl start applyright
sudo systemctl status applyright
```

### 8. Configure Nginx reverse proxy

Create Nginx config:
```bash
sudo nano /etc/nginx/sites-available/applyright-api
```

Add content:
```nginx
server {
    listen 80;
    server_name api.your-domain.com;

    client_max_body_size 5M;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
    }
}
```

Enable the site:
```bash
sudo ln -s /etc/nginx/sites-available/applyright-api /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

## Frontend Deployment

### 1. Build the frontend

On your local machine:
```bash
cd frontend

# Create production .env file
cp .env.production .env
nano .env  # Set your backend API URL

# Install and build
npm ci
npm run build
```

### 2. Deploy to Hostinger

Upload the `dist/` folder contents to your Hostinger `public_html` folder:

```bash
# Using SCP
scp -r dist/* user@your-domain.com:/public_html/

# Or using FTP/SFTP through FileZilla or similar
# Upload contents of dist/ to public_html/
```

### 3. Configure Nginx for frontend

```bash
sudo nano /etc/nginx/sites-available/applyright-frontend
```

Add content:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    root /var/www/applyright/frontend;
    index index.html;

    # React Router support
    location / {
        try_files $uri $uri/ /index.html;
    }

    # Cache static assets
    location /assets/ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

Enable:
```bash
sudo ln -s /etc/nginx/sites-available/applyright-frontend /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

## SSL Certificate (HTTPS)

Install Certbot for Let's Encrypt:
```bash
sudo apt install certbot python3-certbot-nginx -y

# Obtain and install certificates
sudo certbot --nginx -d your-domain.com -d api.your-domain.com

# Auto-renewal is configured automatically
```

## Verification

1. Check backend health:
   ```bash
   curl https://api.your-domain.com/health
   ```

2. Check frontend:
   - Open https://your-domain.com in browser
   - Try registering a new account
   - Upload a resume
   - Generate optimized version

3. Check logs:
   ```bash
   sudo journalctl -u applyright -f
   sudo tail -f /var/log/nginx/error.log
   ```

## Troubleshooting

### Backend issues

```bash
# Check service status
sudo systemctl status applyright

# Restart service
sudo systemctl restart applyright

# View logs
sudo journalctl -u applyright -n 100

# Test database connection
psql -U applyright_user -d applyright -h localhost
```

### Frontend issues

- Clear browser cache
- Check browser console for errors
- Verify API URL in .env
- Check Nginx error logs

### Database issues

```bash
# Reset database (CAUTION: deletes all data)
sudo -u postgres psql
DROP DATABASE applyright;
CREATE DATABASE applyright;
GRANT ALL PRIVILEGES ON DATABASE applyright TO applyright_user;
\q

# Reinitialize
cd ~/applyright/backend
source venv/bin/activate
python -c "from app.database import init_db; init_db()"
```

## Maintenance

### Update backend

```bash
cd ~/applyright/backend
git pull  # or re-upload files
source venv/bin/activate
pip install -r requirements.txt
sudo systemctl restart applyright
```

### Update frontend

```bash
# On local machine
cd frontend
git pull
npm ci
npm run build
# Re-upload dist/ contents
```

### Backup database

```bash
pg_dump -U applyright_user applyright > backup_$(date +%Y%m%d).sql
```

### Restore database

```bash
psql -U applyright_user applyright < backup_20241228.sql
```
