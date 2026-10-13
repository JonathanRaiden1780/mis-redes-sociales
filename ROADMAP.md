# Roadmap — Mis Redes Sociales

Estado: `[x]` completado, `[ ]` pendiente.
Arquitectura en [ARCHITECTURE.md](./ARCHITECTURE.md).

## Objetivo

Generar contenido de venta con IA (imagen, video, guion) y publicarlo o difundirlo
en Instagram, WhatsApp, Facebook y TikTok desde un solo lugar.

## Fases

### Fase 1: Backend y generación ✅ Completada
- [x] FastAPI + SQLite (SQLAlchemy async)
- [x] `content_generator` (guion + copy)
- [x] `llm_amplifier` (pre-prompt con intención de venta)
- [x] `script_enhancer`
- [x] Servicios de imagen
- [x] API REST de generación

### Fase 2: Pipeline de video ✅ Completada
- [x] `voice_service` (edge-tts, gratis, sin API key, multi-idioma)
- [x] `subtitle_service` (SRT con timestamps, segmentación)
- [x] `video_assembler` (ffmpeg: clips + audio + subtítulos, transiciones)
- [x] `task_manager` (progreso, cancelación)
- [x] API de videos (generate/status/list/voices/models/history/delete)
- [x] Integración con Agnes como servicio en NAS

### Fase 3: Publicación ✅ Completada
- [x] Clientes por red social (`social_clients/`)
- [x] `publish.py` (publicación multi-red)
- [x] `diffuse.py` + `whatsapp.py` (difusión por Twilio)
- [x] `campaigns.py`
- [x] `upload.py` (gestión de assets)

### Fase 4: Frontend ⚠️ En progreso
- [x] React + Vite + TypeScript
- [x] Estructura de páginas y componentes
- [ ] Historial de videos en la UI
- [ ] Editor de guion antes de publicar
- [ ] Programación de publicaciones
- [ ] Vista previa del contenido antes de enviar

### Fase 5: Calidad ⏳ Pendiente
- [ ] Tests unitarios de `core/`
- [ ] Tests de los clientes sociales (mocks)
- [ ] CI (lint + test + build)
- [ ] Documentar cada cliente social

## Deuda técnica

- [ ] `agnes-source/` está sin ignorar en git (260 KB de proyecto externo) — añadir a `.gitignore` o convertirlo en submódulo
- [ ] El agente de IA debe usar plantillas deterministas para la estructura; el LLM solo para texto creativo (los modelos pequeños alucinan estructura)

## Verificación

```bash
pytest tests/
ruff check src/ tests/
cd src/client && pnpm build
```

---

**Última actualización:** 2026-10-13
