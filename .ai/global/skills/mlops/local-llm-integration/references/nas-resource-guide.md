# NAS Resource Management Guide

## Docker Resource Limits

### Memory and CPU Constraints

```bash
docker run -d \
  --name service_name \
  --memory=6g \        # RAM limit (4-8g recommended for LLM services)
  --cpus=4 \           # CPU cores (2-6 depending on NAS)
  --memory-swap=8g \   # Swap limit (1.5x memory)
  --oom-kill-disable   # Prevent OOM killer (optional)
```

## NAS Specifications (Typical)

| Component | Budget | Mid-Range | High-End |
|-----------|--------|-----------|----------|
| CPU | 4 cores | 6 cores (i5-i7) | 8+ cores |
| RAM | 8GB | 16GB | 32GB+ |
| GPU | None | Intel UHD | NVIDIA T400+ |
| Storage | 1TB HDD | 2TB SSD | 4TB+ NVMe |

## Service Resource Allocation

| Service | Memory | CPU | Notes |
|---------|--------|-----|-------|
| Backend (FastAPI) | 512MB | 1 core | Lightweight |
| Frontend (React) | 256MB | 0.5 core | Static files |
| SQLite | 128MB | 0.5 core | Embedded |
| Ollama (1.5b model) | 2GB | 2 cores | Fast inference |
| Ollama (12b model) | 8GB | 4 cores | Quality inference |
| Agnes | 4GB | 4 cores | Video generation |

## docker-compose.yml Example with Limits

```yaml
services:
  backend:
    build: .
    ports:
      - "8000:8000"
    deploy:
      resources:
        limits:
          memory: 512M
          cpus: '1.0'
  
  frontend:
    build: ./src/client
    ports:
      - "5173:5173"
    deploy:
      resources:
        limits:
          memory: 256M
          cpus: '0.5'
  
  ollama:
    image: ollama/ollama:latest
    ports:
      - "11537:11434"
    deploy:
      resources:
        limits:
          memory: 6G
          cpus: '4.0'
    volumes:
      - ollama_data:/root/.ollama

volumes:
  ollama_data:
```

## Monitoring Resource Usage

```bash
# Check container stats
docker stats

# Check specific container
docker stats ollama

# Check memory usage
docker exec ollama free -h

# Check disk usage
docker system df
```

## Best Practices

1. **Start small**: Begin with 1.5b-3b models, upgrade if needed
2. **Use limits**: Always set `--memory` and `--cpus` in production
3. **Monitor**: Run `docker stats` regularly to catch memory leaks
4. **Cleanup**: `docker system prune` to remove unused images
5. **Separate data**: Keep model data in named volumes, not bind mounts