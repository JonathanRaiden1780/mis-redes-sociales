---
name: user-style
description: "Preferencias de estilo del usuario."
version: 1.0.0
author: User preferences
license: MIT
platforms: [linux, macos, windows]
---

# User Style Preferences

## Comunicación
- Respuestas concisas, directas, en español
- pnpm como único package manager
- Sin markdown en CLI

## Workflow
- Verificar con lint y tests antes de reportar
- Commit inmediatamente después de cambios
- Documentar en ROADMAP.md

## Código
- 0 errores lint
- Tests pasando
- Verificar funcionamiento real
- NO fabricar resultados
- Verificar con herramientas reales (tests, navegador) antes de reportar

## Diseño
- Minimalismo Stripe/Linear
- Sin "AI aesthetic"
- UI profesional, no "AI aesthetic" (purple gradients, rounded-2xl, padding excesivo)
- Preferir: slate/zinc con acento sutil, bordes sutiles, escala 4px consistente, jerarquía tipográfica clara

## Herramientas
- computer_use: usar element index, no coordenadas pixels (a menos que sea último recurso)
- sudo: solicitar password o usar pkexec, NUNCA inventar comandos que requieran permisos
- Buzz: instalar dependencias GTK antes de reportar que funciona
- Cuando herramienta falla: diagnosticar, no inventar output

## Respuestas en CLI
- Texto plano, sin formatos markdown que no rendericen en terminal
- Ruta absoluta de archivos creados
- No prometer entregas que no se completaron (cron jobs, etc.)