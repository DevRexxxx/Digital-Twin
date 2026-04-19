# Deployment Guide

## Production Deployment

### Prerequisites
- Docker & Docker Compose installed
- Supabase project created
- All API keys configured
- Migration SQL executed in Supabase

### Environment Setup

```bash
# Create production .env
cp .env.example .env.prod

# Edit with production values
SECRET_KEY=your-secure-key-here
ENVIRONMENT=production
LOG_LEVEL=WARNING
TRUST_THRESHOLD=0.85
AUTO_POST_DAYS=30
```

### Database Setup

1. **Create Supabase Project**
   - Go to supabase.com
   - Create new project
   - Get project URL and key

2. **Run Migrations**
   ```bash
   # Copy schema/migration.sql content
   # Paste into Supabase SQL editor
   # Execute
   ```

3. **Verify**
   ```sql
   SELECT * FROM persona_chunks LIMIT 1;
   -- Should show empty table (no error)
   ```

### Docker Deployment

```bash
# Build image
docker build -t digital-twin-proxy:latest .

# Run container
docker run -d \
  --name digital-twin-proxy \
  --env-file .env.prod \
  -v $(pwd)/config:/app/config \
  -v $(pwd)/logs:/app/logs \
  digital-twin-proxy:latest

# Or use Docker Compose
docker-compose -f docker-compose.yml up -d
```

### Monitoring

```bash
# View logs
docker logs -f digital-twin-proxy

# Check health
docker ps | grep digital-twin-proxy

# Monitor resources
docker stats digital-twin-proxy
```

### Scaling

For high-volume scenarios:

```yaml
# docker-compose.prod.yml
version: '3.8'
services:
  digital-twin-proxy:
    # ... base config
    deploy:
      replicas: 3
      resources:
        limits:
          cpus: '0.5'
          memory: 512M
```

### Backup & Recovery

```bash
# Backup Persona Index
pg_dump -h your-db-host -U postgres -d postgres \
  -t persona_chunks > backup.sql

# Restore
psql -h your-db-host -U postgres -d postgres < backup.sql
```

### Scheduled Tasks

Use system cron or container orchestration:

```cron
# Run perception cycle every 6 hours
0 */6 * * * docker exec digital-twin-proxy \
  python -c "from app.main import DigitalTwinApp; \
  DigitalTwinApp().run_perception_cycle()"
```

---

## Kubernetes Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: digital-twin-proxy
spec:
  replicas: 1
  selector:
    matchLabels:
      app: digital-twin-proxy
  template:
    metadata:
      labels:
        app: digital-twin-proxy
    spec:
      containers:
      - name: digital-twin-proxy
        image: digital-twin-proxy:latest
        env:
        - name: ANTHROPIC_API_KEY
          valueFrom:
            secretKeyRef:
              name: api-keys
              key: anthropic
        - name: SUPABASE_URL
          valueFrom:
            configMapKeyRef:
              name: app-config
              key: supabase-url
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
      restartPolicy: Always
```

---

## SSL/TLS Setup

```bash
# With Let's Encrypt
certbot certonly --standalone -d your-domain.com

# In docker-compose.yml, mount certs:
volumes:
  - /etc/letsencrypt/live/your-domain.com:/app/certs:ro
```

---

## Logging & Monitoring

### ELK Stack Integration

```python
# app/services/logger.py
import logging
from pythonjsonlogger import jsonlogger

handler = logging.StreamHandler()
formatter = jsonlogger.JsonFormatter()
handler.setFormatter(formatter)
logger.addHandler(handler)
```

### Metrics Export (Prometheus)

```python
from prometheus_client import start_http_server, Counter

perception_cycles = Counter('perception_cycles_total', 'Total perception cycles')
```

---

## Performance Optimization

### Vector Search Tuning

```sql
-- Increase IVFFlat index size for better accuracy
CREATE INDEX idx_persona_embedding_better 
ON persona_chunks 
USING ivfflat (embedding vector_cosine_ops WITH (lists = 100));
```

### API Rate Limiting

```python
# app/services/rate_limiter.py
from slowapi import Limiter
limiter = Limiter(key_func=lambda: request.headers.get('Authorization'))
```

---

## Disaster Recovery

1. **Regular Backups**
   - Daily automated Supabase backups
   - weekly export to S3

2. **Failover**
   - Container orchestration with auto-restart
   - Multi-region deployment option

3. **Data Recovery**
   - Point-in-time recovery from backups
   - Persona Index can be rebuilt from GitHub/LinkedIn

---

## Cost Optimization

- **Anthropic**: ~$0.01-0.05 per API call
- **Supabase**: Free tier includes 500 MB storage
- **GitHub Actions**: FREE for public repos
- **Total Monthly**: ~$5-10 for hobby tier

---

## Production Checklist

- [ ] All API keys in secure vault (not .env)
- [ ] HTTPS/TLS enabled
- [ ] Database backups automated
- [ ] Monitoring & alerting configured
- [ ] Rate limiting enabled
- [ ] Logging aggregated
- [ ] Secrets rotated regularly
- [ ] Load testing passed
- [ ] Incident response plan documented
- [ ] Team trained on system
