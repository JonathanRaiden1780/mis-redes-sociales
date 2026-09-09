# Scripts de Verificación

## Patrón de Verificación Post-Commit
```bash
cd /ruta/del/proyecto
pnpm run lint 2>&1 | tail -5
pnpm run test 2>&1 | tail -5
```

## Estados Esperados
- Lint: `✖ N problems (0 errors, N warnings)` 
- Tests: `Test Suites: X passed`. `Tests: Y passed`

## Documentación de Roadmap
Actualizar bloques específicos:
- Marcar items completados con [x]
- Actualizar count de tests/services
- Fecha update: `2026-09-03 (Fase X en progreso)`