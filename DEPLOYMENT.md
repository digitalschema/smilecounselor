# Deployment Guide - SMILE Mentor

## Current Deployment

### Server Details
- **Host**: smile-counselor-and-smile-new (GCP)
- **Domain**: https://smilecounselor.seedsofempowerment.org/
- **Port**: 5000
- **Service**: smile-flask-new.service

### Architecture
```
Internet → NGINX (443) → Proxy → Flask App (5000) → SQLite DB
```

### File Locations
- **Application**: `/home/digitalschema/advanced/`
- **Virtual Env**: `/home/digitalschema/myenv/`
- **Database**: `/home/digitalschema/advanced/smile_mentor.db`
- **Service File**: `/etc/systemd/system/smile-flask-new.service`

## Migration Instructions

### 1. Export Database
```bash
# On current server
cd /home/digitalschema/advanced
sqlite3 smile_mentor.db .dump > smile_mentor_backup.sql

# Or copy the entire database file
cp smile_mentor.db /tmp/smile_mentor_backup.db
```

### 2. Backup Current Configuration
```bash
# Service file
sudo cp /etc/systemd/system/smile-flask-new.service /tmp/

# NGINX config
sudo cp /etc/nginx/sites-enabled/smile-new-counselor.conf /tmp/
```

### 3. Deploy to New Server

#### Prerequisites
- Python 3.8+
- pip and virtualenv
- SQLite3

#### Steps
```bash
# 1. Clone repository
git clone https://github.com/digitalschema/smile-mentor.git
cd smile-mentor

# 2. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set environment variables
export OPENAI_API_KEY="your-api-key"

# 5. Import database (if migrating)
sqlite3 smile_mentor.db < smile_mentor_backup.sql

# 6. Test locally
python app.py
# Visit http://localhost:5000

# 7. Set up systemd service (optional)
sudo cp smile-mentor.service /etc/systemd/system/
sudo systemctl enable smile-mentor.service
sudo systemctl start smile-mentor.service

# 8. Configure web server (NGINX/Apache)
# Add reverse proxy configuration
```

### 4. DNS Update
After deploying to new server:
1. Update DNS A record for `smilecounselor.seedsofempowerment.org`
2. Point to new server IP
3. Wait for DNS propagation (up to 48 hours)

### 5. SSL Certificate
```bash
# Using Let's Encrypt
sudo certbot --nginx -d smilecounselor.seedsofempowerment.org
```

## Alternative Deployment Options

### Option 1: Docker
```dockerfile
# Dockerfile example
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
```

### Option 2: Cloud Platform (Heroku, Railway, Render)
1. Add `Procfile`:
   ```
   web: python app.py
   ```
2. Configure environment variables in platform dashboard
3. Deploy via git push or platform CLI

### Option 3: PaaS (Google App Engine, AWS Elastic Beanstalk)
Follow platform-specific deployment guides.

## Environment Variables

Required:
- `OPENAI_API_KEY` - OpenAI API key for GPT integration

Optional:
- `FLASK_ENV` - Set to `production` for production deployment
- `PORT` - Port to run on (default: 5000)

## Monitoring

### Health Checks
- Endpoint: `GET /` should return 200 OK
- Database: Check `smile_mentor.db` file exists and is writable

### Logs
- Application logs: Check Flask stdout/stderr
- Service logs: `journalctl -u smile-flask-new.service -f`

## Rollback Plan

If migration fails:
1. Keep old server running during migration
2. DNS can be reverted to old server IP
3. Database backup available for restore

## Security Checklist

- [ ] OpenAI API key stored securely (environment variable)
- [ ] Database file has proper permissions (600)
- [ ] HTTPS enabled with valid SSL certificate
- [ ] Firewall configured (only ports 80/443 open)
- [ ] Regular database backups scheduled
- [ ] Application dependencies up to date

---

**Document Version**: 1.0
**Last Updated**: October 23, 2025
