# Mapa de mis-redes-sociales

## Qué es y para qué sirve

Motor de contenido para redes sociales: convierte una idea simple en publicaciones optimizadas para Instagram, TikTok, Facebook y WhatsApp. Amplifica prompts con IA, genera imágenes y video (Agnes + ffmpeg) y publica o difunde el resultado. Sirve para automatizar campañas de venta sin entrar a cada red a mano.

## Por dónde empezar

- `README.md`: estado por componente, arquitectura e inicio rápido.
- `MASTERPROMPT.md`: contexto de continuidad para agentes IA (funcionalidades, entry points, variables).
- `ARCHITECTURE.md`: stack, estructura, flujo principal, pipeline de video y enfoque de IA híbrida.
- `src/server/main.py`: entry point de la API FastAPI.
- `src/client/src/main.tsx`: entry point del frontend React.
- `src/server/core/amplifier/`: pipeline de amplificación de prompts.
- `ROADMAP.md`: pendientes.

## Estructura (qué hay en cada carpeta)

| Ruta | Para qué sirve |
|------|----------------|
| `src/server/api/` | Routers REST: generate, videos, publish, diffuse, whatsapp, campaigns, enhance, upload |
| `src/server/core/` | Lógica de negocio: content_generator, llm_amplifier, agnes_client/service, image_service, free_video_generator, amplifier/, social_clients/ |
| `src/server/database/` | Engine y sesión de SQLite (SQLAlchemy + aiosqlite) |
| `src/server/models/` | Modelos: Campaign, GeneratedContent, DiffusionHistory |
| `src/client/` | Frontend React + Vite (components, pages, hooks) |
| `docs/specs/`, `docs/tasks/` | Especificaciones y tareas AIEP |
| `data/` | Datos del proyecto |
| `agnes-source/`, `agnes-video-generator/` | Fuentes/vinculados con el generador de video Agnes |
| `docker-compose.yml`, `Dockerfile` | Despliegue en NAS: app 8000, client 7795, agnes 8765 |
| `pyproject.toml` | Dependencias Python y configuración de ruff/black/mypy/pytest |

## Flujo / datos

1. El usuario escribe una idea en el panel de ampliación del frontend.
2. `llm_amplifier` / `core/amplifier/` la convierte en un prompt optimizado: plantillas deterministas para la estructura y LLM solo para el texto creativo (evita alucinaciones como "labiales para auto").
3. `content_generator` produce el guion y el copy.
4. En paralelo: `image_service` genera imágenes, el pipeline de video ensambla clips (Agnes o free) con voz (edge-tts), subtítulos SRT yffmpeg, y se prepara el texto para difusión.
5. El usuario revisa el resultado en el frontend.
6. `publish.py` publica en Instagram/TikTok/Facebook; `diffuse.py` / WhatsApp (Twilio) difunde por WhatsApp, con modo manual como fallback.
7. SQLite guarda campañas, contenido generado e historial de difusiones.

## Comandos rápidos

- instalar backend: `python -m venv .venv && source .venv/bin/activate && pip install -e ".[dev]"`
- instalar frontend (en `src/client/`): `pnpm install`
- correr backend: `uvicorn src.server.main:app --reload`
- correr frontend: `pnpm dev` (puerto 5173)
- test: `pytest tests/`
- calidad: `ruff check src/ tests/` · `black --check --target-version py312 src/ tests/` · `mypy src/ tests/ --ignore-missing-imports`
- docker: `docker compose up -d`

## Estado y notas

- Rama `master`; último commit `e1c54a1 docs: agregar ARCHITECTURE, ROADMAP y 2 ADRs (faltantes de AIEP)`.
- Origen: `git@github.com:JonathanRaiden1780/mis-redes-sociales.git`.
- README marca como completos backend, frontend, amplificador, Agnes, WhatsApp y publicación.
- `agnes-source/` aparece sin seguimiento en `git status`; revisar antes de commit.
- Reglas NAS: cada servicio declara `networks:`, usar `image:` en vez de `build:` para Portainer e imágenes `linux/arm64` en Synology.
- Las claves y credenciales van en variables de entorno / `.env.example`; este mapa no contiene secretos.
