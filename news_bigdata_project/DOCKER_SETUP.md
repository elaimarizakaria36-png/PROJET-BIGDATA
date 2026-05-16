# Docker Setup Guide

## Quick Start

### Prerequisites
- Docker Desktop installed (https://www.docker.com/products/docker-desktop)
- Docker daemon running

### 1. Build the Image
```bash
cd "c:\Users\hp\OneDrive\Documents\Desktop\projet bigdata\news_bigdata_project"
docker build -t news-pipeline:latest .
```

### 2. Start All Services
```bash
# Start SQL Server, Python Pipeline, and Kafka
docker-compose up -d

# View logs
docker-compose logs -f

# Check status
docker-compose ps
```

### 3. Access Services

| Service | URL/Address | Port |
|---------|-------------|------|
| SQL Server | `localhost` | 1433 |
| SQL Server Admin | `sa` (username) | - |
| Kafka Broker | `localhost:9092` | 9092 |
| Zookeeper | `localhost:2181` | 2181 |

### 4. Connect to SQL Server

From Python:
```python
import pyodbc
conn = pyodbc.connect(
    'Driver={ODBC Driver 17 for SQL Server};'
    'Server=sqlserver;'
    'Database=NewsDW;'
    'UID=sa;'
    'PWD=NewsData@2026;'
)
```

From SSMS:
```
Server: localhost
Authentication: SQL Server Authentication
Login: sa
Password: NewsData@2026
```

### 5. Stop Services
```bash
docker-compose down

# Keep volumes (preserve data)
docker-compose down --volumes
```

## Production Deployment

### Environment-specific Configs

**Development** (docker-compose.yml)
```yaml
environment:
  SA_PASSWORD: "DevPassword123"
```

**Production** (docker-compose-prod.yml)
```bash
docker-compose -f docker-compose-prod.yml up -d
```

### SQL Server Backup
```bash
# Backup database
docker exec news_sqlserver /opt/mssql-tools/bin/sqlcmd \
  -S localhost -U sa -P NewsData@2026 \
  -Q "BACKUP DATABASE NewsDW TO DISK = '/var/opt/mssql/backup/NewsDW.bak'"

# List backups
docker exec news_sqlserver ls /var/opt/mssql/backup/
```

### Data Persistence

Volumes persist data between containers:
```bash
# List volumes
docker volume ls

# Inspect volume
docker volume inspect news_bigdata_project_sqlserver_data

# Backup volume
docker run --rm -v news_bigdata_project_sqlserver_data:/data \
  -v $(pwd)/backup:/backup alpine tar czf /backup/sqlserver.tar.gz /data
```

## Troubleshooting

### SQL Server Won't Start
```bash
# Check logs
docker-compose logs sqlserver

# Health check
docker-compose ps

# Restart SQL Server
docker-compose restart sqlserver

# Wait for health check
docker-compose up --health-check
```

### Pipeline Fails to Connect
```bash
# Verify SQL Server is running
docker exec news_sqlserver /opt/mssql-tools/bin/sqlcmd \
  -S localhost -U sa -P NewsData@2026 -Q "SELECT @@VERSION"

# Check network
docker network inspect news_bigdata_project_news_network

# Recreate network
docker-compose down
docker-compose up -d
```

### Kafka Connection Issues
```bash
# List topics
docker exec news_kafka kafka-topics --list \
  --bootstrap-server kafka:9092

# Publish test message
docker exec news_kafka kafka-console-producer \
  --broker-list kafka:9092 \
  --topic test

# Consume messages
docker exec news_kafka kafka-console-consumer \
  --bootstrap-server kafka:9092 \
  --topic test \
  --from-beginning
```

## Advanced Configuration

### Custom Environment Variables
Create `.env` file:
```bash
SQL_PASSWORD=CustomPassword123
KAFKA_BROKER=kafka:9092
LOG_LEVEL=INFO
```

Use in docker-compose:
```yaml
services:
  sqlserver:
    environment:
      SA_PASSWORD: ${SQL_PASSWORD}
```

### CPU & Memory Limits
```yaml
services:
  sqlserver:
    deploy:
      resources:
        limits:
          cpus: '2.0'
          memory: 4G
```

### Port Mapping
```yaml
services:
  sqlserver:
    ports:
      - "1433:1433"  # Host:Container
```

### Logging
```yaml
services:
  news_pipeline:
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
```

## Performance Optimization

### SQL Server Tuning
```yaml
services:
  sqlserver:
    environment:
      MSSQL_MEMORY_LIMIT_MB: 3072  # 3GB RAM
      MSSQL_COLLATION: SQL_Latin1_General_CP1_CI_AS
```

### Multi-stage Docker Build
```dockerfile
FROM python:3.14-slim AS builder
# Install dependencies

FROM python:3.14-slim
# Copy only necessary files
COPY --from=builder /app /app
```

## Security

### Change Default Passwords
```bash
# Edit docker-compose.yml
environment:
  SA_PASSWORD: "YourVerySecurePassword@2026"
```

### Network Security
```yaml
networks:
  news_network:
    driver: bridge
    driver_opts:
      com.docker.network.bridge.enable_ip_masquerade: "true"
```

### Secrets Management
```bash
# Create Docker secret
echo "MySecurePassword" | docker secret create sql_password -

# Use in compose
services:
  sqlserver:
    secrets:
      - sql_password
```

## CI/CD Integration

### GitHub Actions Example
```yaml
name: Build & Deploy
on: [push]
jobs:
  docker:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: docker/build-push-action@v2
        with:
          push: true
          tags: myrepo/news-pipeline:latest
```

## Monitoring

### Check Container Health
```bash
docker-compose ps

# Output example:
# NAME               STATUS
# news_sqlserver     Up 2 minutes (healthy)
# news_pipeline      Up 2 minutes
# news_kafka         Up 2 minutes
```

### View Resource Usage
```bash
docker stats

# Real-time CPU, memory, network, block I/O
```

### Log Aggregation
```bash
# Combine all logs
docker-compose logs --tail=50

# Follow live logs
docker-compose logs -f --tail=10
```

## Cleanup

```bash
# Remove stopped containers
docker container prune

# Remove unused images
docker image prune

# Remove unused volumes
docker volume prune

# Complete cleanup
docker system prune --all --volumes
```

## Next Steps
1. Review [COMPLETE_PIPELINE.md](COMPLETE_PIPELINE.md) for architecture
2. Review [POWERBI_SETUP.md](POWERBI_SETUP.md) for dashboard setup
3. Configure your Power BI connection
4. Set up monitoring and alerting

---

**Last Updated**: May 11, 2026
**Docker Version**: 3.8
**Status**: ✅ Ready for Production
