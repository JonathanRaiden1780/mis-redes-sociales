# ADR-001: Enfoque híbrido (plantillas + LLM) para la generación de contenido

**Fecha:** 2026-10-13
**Estado:** Aceptado

## Contexto

La plataforma genera contenido de venta (guiones, captions, prompts de imagen)
usando LLMs. Inicialmente se delegaba **todo** al modelo, incluida la estructura
del contenido.

Con modelos pequeños locales (1.5b), la salida estructurada es poco fiable. Caso
real observado: el usuario pide contenido para "labiales nuevos" y el modelo
genera "labiales para auto" (*lipstick for cars*) — una alucinación que rompe el
resultado y es difícil de detectar automáticamente.

## Decisión

Separar responsabilidades:

- **Plantillas deterministas** para la estructura: clasificación de producto,
  construcción del prompt de imagen, detección del tipo de venta.
- **LLM solo para texto creativo**: caption, hashtags, CTA, variaciones de guion.

El LLM nunca decide la estructura ni los campos obligatorios.

## Consecuencias

**Positivas**
- La estructura es correcta por construcción, no por suerte del modelo.
- Funciona con modelos pequeños y gratis (sin depender de un modelo grande).
- Los fallos del LLM quedan confinados al texto creativo, donde son visibles y
  corregibles por el usuario.

**Negativas**
- Menos flexibilidad: añadir un tipo de contenido nuevo requiere tocar plantillas.
- Hay que mantener dos rutas de código (plantilla y LLM) en vez de una.

## Alternativas descartadas

- **Solo LLM con prompt más estricto**: probado, los modelos pequeños siguen
  alucinando la estructura.
- **Modelo grande en la nube**: coste por uso y dependencia de un proveedor
  externo; el proyecto prioriza free-tier.
