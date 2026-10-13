# ADR-002: Agnes como servicio externo en el NAS (no embebido)

**Fecha:** 2026-10-13
**Estado:** Aceptado

## Contexto

La generación de video requiere un modelo de difusión (Agnes). Hay dos formas de
integrarlo: embeberlo en el backend FastAPI, o correrlo como servicio aparte.

Restricciones reales del entorno:
- El NAS es ARM64 (RK3588C) con 8 GB de RAM y comparte CPU con el resto del stack.
- Agnes necesita sus propias dependencias pesadas (torch, modelos de difusión).
- El PC (Zorin, x86_64) se usa para cómputo pesado; el NAS sirve I/O y servicios.

## Decisión

Agnes corre como **contenedor independiente** en el NAS, y el backend lo consume
por HTTP (`agnes_client.py` / `agnes_service.py`).

```yaml
services:
  app:    # FastAPI
  agnes:  # ghcr.io/lcy362/agnes-video-generator (linux/arm64), puerto 8765
```

Reglas obligatorias del compose:
- Cada servicio declara `networks:` — el bridge por defecto rompe la resolución DNS.
- Usar `image:` en vez de `build:` para stacks de Portainer (le falta contexto de build).
- Imágenes `linux/arm64` para Synology.

## Consecuencias

**Positivas**
- El backend se puede reiniciar/actualizar sin tocar Agnes.
- Si Agnes no está disponible, el backend puede caer a un generador alternativo
  (`free_video_generator`) en vez de fallar entero.
- Aislamiento de recursos: se puede limitar CPU/RAM de Agnes por separado.

**Negativas**
- Un punto de fallo más (hay que verificar que Agnes arrancó).
- Latencia de red local en cada generación (menor que el tiempo del modelo).
- Hay que mantener la versión de Agnes compatible con el cliente.

## Alternativas descartadas

- **Embeber Agnes en el backend**: un fallo del modelo tumba la API completa, y
  las dependencias pesadas complican el build de la imagen.
- **Generar video en el PC y subirlo**: introduce un paso manual y rompe la
  automatización.
