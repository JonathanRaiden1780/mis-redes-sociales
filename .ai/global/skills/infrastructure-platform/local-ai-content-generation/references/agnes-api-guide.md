# Agnes Video Generator — API Reference

## Setup

### Local Python (Recommended)
```bash
git clone --depth 1 https://github.com/lcy362/agnes-video-generator.git
cd agnes-source
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
echo "AGNES_API_KEY=your-key" > .env
.venv/bin/python server.py
# http://localhost:8765
```

### Docker
```bash
echo "PAT" | docker login ghcr.io -u USERNAME
docker run -d --name agnes -p 8765:8765 \
  -e AGNES_API_KEY=key \
  -v agnes_data:/app/.working_dir \
  ghcr.io/lcy362/agnes-video-generator/free-short-video:6.3.0
```

## Authentication

```bash
curl -X POST http://localhost:8765/api/config \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "api_key=YOUR_KEY"
```

## Endpoints

### Image Generation
```bash
curl -X POST http://localhost:8765/api/image/generate \
  -H "Content-Type: multipart/form-data" \
  -F "prompt=luxury perfume bottle"
```

### Simple Video
```bash
curl -X POST http://localhost:8765/api/tasks/simple \
  -H "Content-Type: multipart/form-data" \
  -F "prompt=product showcase" \
  -F "mode=t2v" \
  -F "duration=5"
```

### Creative Video (Multi-scene)
```bash
curl -X POST http://localhost:8765/api/tasks/creative \
  -H "Content-Type: application/json" \
  -d '{"idea": "product launch", "scene_count": 3}'
```

### Check Status
```bash
curl http://localhost:8765/api/tasks/{task_id}
```

### Download Result
```bash
curl http://localhost:8765/api/image/{task_id} -o image.png
curl http://localhost:8765/api/video/{task_id} -o video.mp4
```

## Models

| Type | Model |
|------|-------|
| Text | agnes-2.0-flash |
| Image | agnes-image-2.1-flash |
| Video | agnes-video-v2.0 |

## Task Types

| Type | Endpoint | Description |
|------|----------|-------------|
| Simple Video | `/api/tasks/simple` | Single prompt → video |
| Creative | `/api/tasks/creative` | AI screenplay → multi-scene |
| Manuscript | `/api/tasks/manuscript` | Long text → video |
| Anchor | `/api/tasks/anchor` | Digital human presenter |
| Poetry | `/api/tasks/poetry` | Poetry → video |
| Simple Image | `/api/image/generate` | Text → image |

## Common Issues

| Issue | Solution |
|-------|----------|
| 403 on Docker pull | PAT needs `read:packages` permission |
| "未配置 API Key" | POST to `/api/config` with key |
| Task timeout | Generation takes 2-5 minutes |
| Rate limit | Free key has daily limits |