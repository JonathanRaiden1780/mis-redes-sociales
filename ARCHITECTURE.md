# Arquitectura — Mis Redes Sociales

> Plataforma para generar contenido de venta (imágenes, video, guiones) con IA y
> publicarlo en Instagram, WhatsApp, Facebook y TikTok.
> Contexto de continuidad en [MASTERPROMPT.md](./MASTERPROMPT.md).

## Objetivo

Automatizar la creación y difusión de contenido de venta: generar el contenido con
IA (imagen/video/texto), revisarlo, y publicarlo o difundirlo por WhatsApp.

## Stack

| Capa | Tecnología |
|------|-----------|
| Backend | FastAPI + Uvicorn |
| Frontend | React + Vite + TypeScript |
| BD | SQLite (SQLAlchemy + aiosqlite) |
| LLM | Ollama local / proveedores free-tier |
| TTS | edge-tts (gratis, sin API key) |
| Video | moviepy + ffmpeg |
| Mensajería | Twilio (WhatsApp) |
| Video IA | Agnes (contenedor en NAS) |
| Paquetería | pnpm (cliente) / pip (servidor) |

## Estructura

```
mis-redes-sociales/
├── src/
│   ├── server/
│   │   ├── main.py              # Entry point FastAPI
│   │   ├── api/                 # Endpoints REST
│   │   │   ├── generate.py      # Generación de contenido
│   │   │   ├── videos.py        # Pipeline de video
│   │   │   ├── publish.py       # Publicación a redes
│   │   │   ├── diffuse.py       # Difusión WhatsApp
│   │   │   ├── enhance.py       # Mejora de guiones
│   │   │   ├── upload.py        # Subida de assets
│   │   │   ├── whatsapp.py      # Integración Twilio
│   │   │   └── campaigns.py     # Campañas
│   │   ├── core/                # Lógica de negocio
│   │   │   ├── content_generator.py
│   │   │   ├── llm_amplifier.py     # Pre-prompt + amplificación
│   │   │   ├── script_enhancer.py
│   │   │   ├── image_service.py / image_generation_service.py
│   │   │   ├── bgm_service.py
│   │   │   ├── agnes_client.py / agnes_service.py
│   │   │   ├── free_video_generator.py
│   │   │   ├── amplifier/
│   │   │   └── social_clients/      # Clientes por red social
│   │   ├── database/            # Sesión y migraciones SQLite
│   │   ├── models/              # Modelos SQLAlchemy
│   │   └── data/                # Datos semilla
│   └── client/                  # React + Vite
│       ├── components/
│       ├── pages/
│       └── hooks/
├── docker-compose.yml           # Despliegue en NAS
├── Dockerfile
├── pyproject.toml
└── MASTERPROMPT.md
```

## Flujo principal

```
[Producto/promo] → [llm_amplifier: pre-prompt con intención de venta]
                        ↓
              [content_generator: guion + copy]
                        ↓
     ┌──────────────────┼──────────────────┐
     ↓                  ↓                  ↓
[image_service]   [video pipeline]   [texto para difusión]
     ↓                  ↓                  ↓
     └──────────────────┴──────────────────┘
                        ↓
              [Revisión del usuario]
                        ↓
        [publish.py → redes] / [diffuse.py → WhatsApp]
```

### Pipeline de video
`free_video_generator` / `agnes_service` → clips → `voice_service` (edge-tts) →
`subtitle_service` (SRT) → `video_assembler` (ffmpeg: clips + audio + subtítulos,
con transiciones fade/slide) → `task_manager` (progreso y cancelación).

## Enfoque de IA

**Híbrido, no solo LLM.** Modelos pequeños (1.5b) alucinan en salida estructurada
—un caso real: el usuario pide "labiales nuevos" y el modelo genera "labiales para
auto" (lipstick for cars). Por eso:

- **Plantillas deterministas** para la estructura: clasificación de producto,
  prompt de imagen, detección de tipo de venta.
- **LLM solo para texto creativo**: caption, hashtags, CTA.

Preferencia por free-tier: edge-tts (TTS), HuggingFace free, Gemini free, Ollama local.

## Despliegue en NAS

```yaml
services:
  app:      # FastAPI, puerto 8000
  agnes:    # ghcr.io/lcy362/agnes-video-generator (linux/arm64), puerto 8765
```

**Reglas:** cada servicio declara `networks:` (el bridge por defecto rompe DNS);
usar `image:` en vez de `build:` para stacks de Portainer; imágenes `linux/arm64`
para Synology.

## Verificación

```bash
# Backend
pytest tests/
ruff check src/ tests/
black --check --target-version py312 src/ tests/
mypy src/ tests/ --ignore-missing-imports

# Frontend
cd src/client && pnpm build
```

## Pitfalls

| Síntoma | Causa | Solución |
|---|---|---|
| ffmpeg no encontrado | No está en PATH del sistema | Exportar `/home/jonathanh/bin/ffmpeg` explícitamente |
| Video sin subtítulos | SRT con timestamps desalineados | Revisar `subtitle_service` antes del ensamblado |
| Contenido irrelevante | LLM alucinando estructura | Usar plantilla determinista, no LLM, para la estructura |
| Agnes inalcanzable | Contenedor no arrancó o red distinta | Verificar `depends_on` y `networks` |

---

**Última actualización:** 2026-10-13
