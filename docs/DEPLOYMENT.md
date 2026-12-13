# Production Deployment Guide — `api.mogakamokaya.tech`

Do not deploy until ready and environment secrets are provisioned.

---

## Render Web Service
1. Create a Python web service with `backend/` as its root directory.
2. Set the build command to `bash build.sh`. It installs `requirements-prod.txt` and collects static assets for WhiteNoise.
3. Configure these environment variables in Render (never commit their values):
   - `SECRET_KEY`: generate a new Django secret.
   - `DEBUG=False`.
   - `DATABASE_URL`: Neon PostgreSQL connection string with `sslmode=require`.
   - `ALLOWED_HOSTS`: the Render hostname (for example, `your-service.onrender.com`) and any API custom domain.
   - `CORS_ALLOWED_ORIGINS`: exact frontend origins, such as `https://mogakamokaya.tech`.
   - `CSRF_TRUSTED_ORIGINS`: HTTPS frontend/API origins used for Django admin or session-authenticated requests.
   - `AWS_STORAGE_BUCKET_NAME`, `AWS_S3_REGION_NAME`, `AWS_ACCESS_KEY_ID`, and `AWS_SECRET_ACCESS_KEY` for an S3-compatible media bucket. Set `AWS_S3_ENDPOINT_URL` and `AWS_S3_CUSTOM_DOMAIN` when required by the provider. The bucket or custom domain must serve portfolio images publicly; the app deliberately fails to start in production without a configured bucket.
4. Set the start command to:
   ```sh
   python manage.py migrate --noinput && gunicorn config.wsgi:application --bind 0.0.0.0:$PORT --workers 2 --timeout 120
   ```
5. Set the health check path to `/api/health/`.

The Render filesystem is not used for production media; configure durable S3-compatible object storage. Static files are served through WhiteNoise.

---

## 1. PostgreSQL Provisioning
On the target database host (`postgres` superuser):
```sql
CREATE USER mogaka_admin WITH PASSWORD 'strong-random-password';
CREATE DATABASE mogaka_portfolio OWNER mogaka_admin;
GRANT ALL PRIVILEGES ON DATABASE mogaka_portfolio TO mogaka_admin;
```
Verify connectivity before starting the app:
```bash
psql -h localhost -U mogaka_admin -d mogaka_portfolio -c "SELECT version();"
```

---

## 2. Environment Variables
Copy `backend/.env.example` to `backend/.env`:
1. Generate a 50+ char `SECRET_KEY`:
   ```bash
   python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
   ```
2. Set `DEBUG=False`, `ALLOWED_HOSTS=api.mogakamokaya.tech`, and database credentials.
3. Confirm `CORS_ALLOWED_ORIGINS` matches the exact frontend origin (`https://mogakamokaya.tech`).

---

## 3. Running via Docker Compose (Recommended)
```bash
cd backend
docker compose -f docker-compose.prod.yml --env-file .env build
docker compose -f docker-compose.prod.yml --env-file .env up -d
docker compose -f docker-compose.prod.yml exec web python manage.py createsuperuser
```
The container runs `migrate --noinput`, `collectstatic --noinput`, and launches `gunicorn config.wsgi:application` on `127.0.0.1:8000`.

---

## 4. Reverse Proxy, TLS & Static/Media Storage
1. Install Nginx site config from `backend/deploy/nginx-api.mogakamokaya.tech.conf` into `/etc/nginx/sites-available/api.mogakamokaya.tech`.
2. Obtain TLS certificate with Certbot:
   ```bash
   sudo certbot --nginx -d api.mogakamokaya.tech
   ```
3. Static files are served via WhiteNoise (`CompressedManifestStaticFilesStorage`) and/or Nginx `/static/`.
4. Uploaded project screenshots (`MEDIA_ROOT`) persist in the Docker volume `media_files` (or switch `STORAGES["default"]` to S3/Cloudflare R2 via `django-storages` if scaling horizontally).

---

## 5. Health Check Verification
```bash
curl -fsS https://api.mogakamokaya.tech/api/health/
# Expected: {"status":"ok","database":"connected"}
```
Also verify OpenAPI documentation:
- `https://api.mogakamokaya.tech/api/schema/`
- `https://api.mogakamokaya.tech/api/docs/`
- `https://api.mogakamokaya.tech/api/redoc/`

---

## 6. Database Backups & Restore
### Daily Automated Backup (`cron` on host)
```bash
# 02:30 UTC daily backup retained for 14 days
30 2 * * * docker exec backend-db-1 pg_dump -U mogaka_admin -Fc mogaka_portfolio > /var/backups/portfolio_$(date +\%F).dump && find /var/backups -name "portfolio_*.dump" -mtime +14 -delete
```

### Restore Procedure
```bash
pg_restore -h localhost -U mogaka_admin -d mogaka_portfolio --clean --if-exists /var/backups/portfolio_YYYY-MM-DD.dump
```
