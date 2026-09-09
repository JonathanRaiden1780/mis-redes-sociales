---
name: feature-parity-audit
description: "Two codebases, same product: are they at parity?"
---

# feature-parity-audit

## Trigger
Dos codebases que implementan el mismo producto (Angular vs React, iOS vs Android, v1 vs v2, backend vs frontend) y se pregunta si están a la par, qué falta en cada uno, o cuál tiene ventaja en qué capa.

## Qué produce
- Matriz de paridad por área de dominio (cuentas, transacciones, presupuestos, etc.) con estado: **Par / Ventaja-A / Ventaja-B / Solo-A / Solo-B**.
- Veredicto directo: sí/no a "están a la par", y en qué capas diverge.
- Lista de características exclusivas de cada lado.

## Pasos

1. **Ubicar ambos proyectos.** Busca directorios, package.json, YAMLs de registro (AIEP, etc.). Si hay dos ubicaciones posibles (ej. `proyectos/` y `Projects/AI-Engineering-Platform/projects/`), revisar ambas.

2. **Leer los manifiestos.** package.json de cada lado (dependencias, scripts). Si existen YAMLs de AIEP o equivalentes, léelos — a veces resumen el alcance.

3. **Enumerar servicios/features de cada lado.**
   - Busca archivos por patrón: `*.service.ts`, `*.ts` en `services/`, o equivalente según el stack.
   - Lee los nombres y, cuando el nombre sea ambiguo, lee el contenido brevemente para confirmar el dominio.
   - También busca pantallas/pages, stores, types — un servicio sin UI no es feature entregado.

4. **Leer lo que sea necesario para no equivocar el dominio.** Si un servicio tiene nombre genérico (`notificationService`), leer su contenido para saber si es push real, notificaciones locales, o solo modelo de datos.

5. **Armar la matriz por área de dominio.** Para cada área (cuentas, transacciones, presupuestos, metas, préstamos, inversiones, deudas, recurrencia, divisas, export, notificaciones, offline, biométrica, OCR, gamificación, etc.):
   - ¿Está en A? ¿Está en B? ¿Es equivalente o solo nominal?
   - Marcar: **Par / Ventaja-A / Ventaja-B / Solo-A / Solo-B**.

6. **Identificar características exclusivas.** Lista separada: qué tiene A que B no tiene, y viceversa.

7. **Veredicto.** Frase directa: si el núcleo financiero está alineado pero divergen en capas nativas/extra, decirlo explícitamente. No diluir en "son similares pero con diferencias".

## Pitfalls

- **No asumir que nombres iguales = feature igual.** `notificationService` puede ser solo modelo de datos en un lado y push real en el otro. Leer contenido brevemente evita falsos positivos.
- **No contar un servicio como feature entregado si no tiene UI o uso real.** Un store sin pantalla, o una service sin quien la llame, no está "entregado".
- **No mezclar paridad de código con paridad de dependencia.** Tener `expo-notifications` en package.json no significa que la app lo use. Verificar uso real.
- **Enumerar por dominio, no por archivo.** Una área puede estar dispersa en varios archivos (store + service + screen). Agrupar por lo que el usuario experimenta.
- **Verificar ubicación real del proyecto.** Un proyecto puede vivir en dos lugares con propósitos distintos (ej. `proyectos/` vs `Projects/AI-Engineering-Platform/projects/`). No asumir que son lo mismo.

## Referencias
- `references/parity-audit-example.md` — ejemplo de sesión real: Finanzeasy (Angular) vs FinanzeasyReact (React).
