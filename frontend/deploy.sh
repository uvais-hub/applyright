#!/bin/bash
# Deploy script for ApplyRight Frontend on Hostinger

set -e

echo "Starting ApplyRight Frontend deployment..."

# Install dependencies
echo "Installing dependencies..."
npm ci

# Build for production
echo "Building for production..."
npm run build

# The dist/ folder contains the static files to upload
echo "Build completed. Files are in dist/ directory"
echo "Upload contents of dist/ to Hostinger public_html folder"

# Optional: Deploy to specific hostinger path using rsync or ftp
# rsync -avz --delete dist/ user@hostinger:/public_html/
# or
# ncftpput -R -v -u username -p password ftp.hostinger.com /public_html dist/*

echo "Deployment completed successfully!"
