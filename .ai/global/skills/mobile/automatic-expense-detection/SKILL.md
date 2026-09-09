---
name: automatic-expense-detection
description: Detectar gastos bancarios sin Open Banking.
---

# Detección automática de gastos desde notificaciones bancarias

**Clase de tarea:** autofill financiero sin integración bancaria directa (Open Banking, Tink, Belvo, Plaid).

**Cuándo usar:**
- Open Banking es burocrático o los bancos no están disponibles en los proveedores.
- El usuario recibe notificaciones push o SMS de los bancos en el dispositivo móvil.
- Se quiere detectar movimientos automáticamente y confirmarlos antes de registrarlos.
- Plataforma: Android (NotificationListenerService nivel 2) o solo notificaciones que llegan a tu app (nivel 1). iOS tiene cobertura limitada.

**Qué NO es:** integración bancaria directa. Esto es parseo de texto que llega al dispositivo, no consulta a APIs de banco.

---

## Arquitectura del módulo

```
[Origen de notificaciones]
   │
   ├─ Nivel 1: expo-notifications (cualquier notificación que llegue a tu app)
   ├─ Nivel 2: NotificationListenerService nativo en Android (todas las notificaciones del sistema)
   └─ Opción SMS: expo-sms o módulo nativo (solo builds privados/house en Android 10+)
   │
   ▼
[parseoDeNotificaciones.extractAll(texto)]
   │
   ├─ Detectar banco (palabras clave, score)
   ├─ Extraer monto (regex específico por banco → genérico)
   ├─ Inferir tipo (gasto / ingreso / desconocido)
   ├─ Extraer descripción (limpiar montos, palabras técnicas, ≤120 chars)
   ├─ Detectar pregunta de autorización en la notificación
   └─ Fecha (extraída del texto o fecha actual)
   │
   ▼
[PendienteTransaccion] → SQLite local (tabla pending_transactions)
   │
   ├─ NO se sincroniza a Supabase hasta confirmación
   └─ El usuario decide en pantalla de "duad"
        ├─ ✓ Aceptar → transactionService.create() (usa la infraestructura existente de sync)
        ├─ ✗ Rechazar → se descarta
        └─ ✎ Editar → ajustar antes de aceptar
```

---

## Tipos

```ts
export type BancoDetectado =
  | 'BBVA' | 'Banamex' | 'Nu' | 'MercadoPago' | 'Plata'
  | 'Openbank' | 'RappiCard' | 'NonoCard' | 'Otros';

export interface ParsedNotification {
  banco: BancoDetectado;
  monto: number;
  descripcion: string;
  fecha: string;          // ISO
  esGasto: boolean;
  confianza: number;      // 0–1
  autorizadoEnNotif: boolean;
  textoOriginal: string;
  meta?: Record<string, string>;
}

export interface PendienteTransaccion {
  id: string;
  userId: string;
  textoOriginal: string;
  banco: BancoDetectado;
  monto: number;
  descripcion: string;
  fecha: string;
  esGasto: boolean;
  confianza: number;
  autorizadoEnNotif: boolean;
  cuentaSugeridaId: string | null;
  cuentaSeleccionadaId: string | null;
  estado: 'pendiente' | 'confirmado' | 'rechazado';
  creadoEn: string;
  confirmadoEn?: string;
  rechazadoEn?: string;
  transactionId?: string;
  categoriaSugerida?: string;
  editable?: boolean;
}
```

---

## Parser (`parseoDeNotificaciones`)

### Métodos

- `extractAll(textoOriginal: string): ParsedNotification | null` — pipeline completo
- `sugerirCuenta(parsed, cuentas): string | null` — sugiere cuenta por banco detectado
- `crearPendiente(parsed, userId, cuentaSugeridaId): PendienteTransaccion`
- `esCandidato(texto): boolean` — filtro rápido para descartar ruido

### Capas del extractor

1. **Detección de banco.** Mapa de palabras clave por banco con score. Ordenar del más específico al más genérico: RappiCard y NonoCard antes que "tarjeta" genérica; Nu antes que palabras sueltas como "negocio". Ver referencia de formatos.

2. **Extractor específico por banco.** Regex por banco que captura monto y, si es posible, descripción. Cada extractor decide si es ingreso/gasto basándose en palabras clave:
   - Gasto: `cargo`, `compra`, `retiro`, `pago`, `debito`, `saque`, `anulacion`, `señalado`, `refil`, `recarga`, `emision`, `corte`, `mpg`, `transaccion negativa`, `egreso`
   - Ingreso: `deposito`, `ingreso`, `recibo`, `recibiste`, `recibido`, `abono`, `adelanto`, `nomina`, `transferencia.*recib`, `transferencia.*entrada`

3. **Extractor genérico de monto.** Si no hay extractor específico, buscar patrón de monto (`$1,234.56`, `$ 1.234,56`, secuencia numérica con dos decimales). Si no hay monto → no es transacción.

4. **Extracción de descripción.** Quitar montos, símbolos de moneda, palabras técnicas (tarjeta, terminal, comercio, transacción, autorización, referencia, valor, concepto), dejar la primera frase significativa ≤ 120 caracteres.

5. **Detección de autorización en la notificación.** Regex de frases como "autorizaste", "confirmaste esta compra", "es ésta la transacción", "responda S/N". Si el banco pregunta en la notificación, eso es señal de confianza extra.

6. **Fecha.** Extraer del texto si contiene `DD/MM/AAAA` o `DD-MM-AAAA`. Si no, usar la fecha actual (cuando la app recibe la notificación).

### Criterio de gasto vs ingreso

Regla simple y corresponder con la descripción real extraída:
- Si el texto contiene palabras de salida → gasto.
- Si el texto contiene palabras de entrada → ingreso.
- Si no hay palabras claras y no hay pregunta de autorización → por defecto gasto (más conservador para un registro de gastos).

### Sugerencia de cuenta (`sugerirCuenta`)

1. Normalizar nombre del banco detectado y del campo `bank` de la cuenta (lowercase + quitar acentos).
2. Mapa de equivalencias: `citibanamex` → `banamex`, `finclick` → `plata`, `nubank` → `nu`, `rappicard` → `rappi`, `moni` → `nono`, `nonocard` → `nono`.
3. Si hay cuenta cuyo `bank` coincide con el banco detectado → devolver su `id`.
4. Si es gasto y no hay cuenta del banco: primero tarjeta de crédito registrada (`type === 'CREDIT'`), luego débito.
5. Si es ingreso: preferir débito/ahorro.
6. Fallback: primera cuenta registrada, o `null` si no hay ninguna.

El usuario puede cambiar la cuenta en la pantalla de confirmación. La sugerencia es solo eso: una sugerencia pre-seleccionada.

---

- **Almacenamiento de pendientes** ✅ IMPLEMENTADO

Tabla SQLite local (añadir a `offline.ts` o a su propio módulo). No duplicar infraestructura de sync: los pendientes son locales hasta que el usuario confirma.

**Archivos creados:**
- `src/types/pending.ts` — tipos `BancoDetectado`, `ParsedNotification`, `PendienteTransaccion`, `BANCOS_LISTA`
- `src/services/pendingService.ts` — parser regex + sugeridor de cuenta
- `src/services/notificationDetectionService.ts` — listener notificaciones + push notification al detectar
- `src/store/pendingStore.ts` — store Zustand persistido
- `src/screens/PendingTransactionsScreen.tsx` — pantalla "duad" de confirmación

**Archivos modificados:**
- `src/types/index.ts` — incluye `RootStackParamList`, `MainTabParamList`, `BankTransaction`
- `src/navigation/AppNavigator.tsx` — import + registro PendingTransactions + startListener()
- `src/store/financeStore.ts` — agregado hook `confirmPendingTransaction`
- `src/services/pushNotificationService.ts` — channelId opcional
- `src/screens/AccountsScreen.tsx` — FAB secundario para acceder a PendingTransactions

**Tests:** 13 suites, 116 tests pasados - 0 errores lint

```sql
CREATE TABLE IF NOT EXISTS pending_transactions (
  id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL,
  texto_original TEXT NOT NULL,
  banco TEXT NOT NULL,
  monto REAL NOT NULL,
  descripcion TEXT NOT NULL,
  fecha TEXT NOT NULL,
  es_gasto INTEGER NOT NULL DEFAULT 1,
  confianza REAL NOT NULL DEFAULT 0.5,
  autorizado_en_notif INTEGER NOT NULL DEFAULT 0,
  cuenta_sugerida_id TEXT,
  cuenta_seleccionada_id TEXT,
  estado TEXT NOT NULL DEFAULT 'pendiente',
  categoria_sugerida TEXT,
  creado_en TEXT NOT NULL,
  confirmado_en TEXT,
  rechazado_en TEXT,
  transaction_id TEXT
);
```

Operaciones mínimas:
- Crear pendiente (desde parser)
- Listar pendientes `estado = 'pendiente'` del usuario
- Confirmar: crear transacción real vía `transactionService.create()`, guardar `transactionId`, marcar como `confirmado`
- Rechazar: marcar como `rechazado`
- Editar: permitir ajustar descripción, monto, categoría, cuenta antes de confirmar

---

## Pantalla de "duad" (confirmación)

Pantalla que lista las pendientes sin confirmar. Por cada pendiente mostrar:
- Banco (badge con color por banco)
- Monto formateado (`Intl.NumberFormat('es-MX', { style: 'currency', currency: 'MXN' })`)
- Descripción extraída
- Fecha
- Indicador de confianza (si es bajo, hay que revisar más cuidadosamente)
- Cuenta sugerida (con botón de cambiar → selector de cuentas registradas, reusando `AutocompleteDropdown` existente)
- Si es gasto con tarjeta de crédito, sugerir categoría según descripción (usar el mismo mecanismo de keywords que la pantalla `AddTransaction`)

Botones por pendiente:
- ✓ Aceptar → convierte a transacción (usa el servicio de transacciones existente), marca como confirmado, guarda `transactionId`
- ✗ Rechazar → marca como rechazado, descartar
- ✎ Editar → permite ajustar descripción, monto, categoría, cuenta antes de confirmar

La pantalla se puede añadir como tab nueva o como modal desde el tab de Movimientos.

---

## Origen de las notificaciones — niveles

### Nivel 1 — Notificaciones que llegan a tu app (`expo-notifications`)

- No requiere permisos especiales ni módulo nativo.
- Solo captura notificaciones dirigidas a tu app (push de los bancos que se registran, notificaciones locales que tú emites como proxy).
- Parsear el texto de la notificación cuando llega en foreground/background.
- Implementación rápida para validar el parser sin tocar nativo.

### Nivel 2 — NotificationListenerService nativo (Android)

- Lee todas las notificaciones del sistema, sin importar de qué app vengan.
- Requiere:
  - Permiso especial: el usuario debe activar "Acceso a notificaciones" en Ajustes > Aplicaciones > Avanzado > Acceso a notificaciones y encender tu app.
  - Módulo nativo (Java/Kotlin) que registre `NotificationListenerService` y lo exponga a JS vía `EventEmitter` o callback.
  - Development build con expo prebuild (EAS build).
  - Filtro por package name de bancos o por contenido (palabras clave de bancos en el texto de la notificación).
- Es la única forma de capturar gastos de fondo sin que el usuario tenga que estar en tu app ni registrarse en los bancos.

### Configuración de permisos Android

**app.json** — agregar plugin expo-notifications:
```json
"plugins": [
  ["expo-notifications", {
    "iconName": "./assets/icon.png",
    "color": "#ffffff"
  }]
]
```

**AndroidManifest.xml** — permisos necesarios:
```xml
<uses-permission android:name="android.permission.POST_NOTIFICATIONS" />
<uses-permission android:name="android.permission.BIND_NOTIFICATION_LISTENER_SERVICE" />
<uses-permission android:name="android.permission.ACCESS_NOTIFICATION_POLICY" />

<service
    android:name="com.jondevs.Finanzeasy.NotificationListenerService"
    android:permission="android.permission.BIND_NOTIFICATION_LISTENER_SERVICE"
    android:exported="true">
    <intent-filter>
        <action android:name="android.service.notification.NotificationListenerService" />
    </intent-filter>
    <meta-data
        android:name="android.service.notification.notification_listener_service"
        android:resource="@xml/notification_listener_service" />
</service>
```

**Pasos para EAS build:**
1. Ejecutar `eas build --platform android` (genera APK/AAB con permisos)
2. El usuario instala y ve solicitud de permisos
3. El usuario habilita "Acceso a notificaciones" en Ajustes > Aplicaciones > Finanzeasy > Permisos

### Opcional — SMS

- Algunos bancos envían movimientos por SMS. `expo-sms` o un módulo nativo puede leer SMS.
- El permiso `READ_SMS` es restrictivo en Android 10+ y Play Store lo restringe. Solo viable para builds privados/house.
- Si el usuario tiene build privado, añadir lectura de SMS como fuente complementaria.

---

## Diseño para el cambio

Separar la capa de parseo (pura lógica JS) de la capa de entrada de notificaciones. El parseo debe funcionar igual si la entrada viene de:
- `expo-notifications` (nivel 1)
- listener nativo (nivel 2)
- entry manual de prueba

Crear una interfaz `NotificationSource` que entregue texto sin importar el origen. Así se puede testear el parser con texto simulado sin tocar nativo, y se puede cambiar la fuente de notificaciones sin tocar el parseo.

---

## Integración con proyecto existente

Si el proyecto ya tiene:
- `expo-notifications` → usar para nivel 1; capturar notificaciones que llegan a la app con el listener existente
- `expo-background-fetch` / `expo-task-manager` → el parser puede correr en el background task para procesar notificaciones acumuladas
- SQLite con `expo-sqlite` + `offline.ts` → añadir tabla `pending_transactions` al mismo esquema o en su propio módulo
- `zustand` stores → añadir `usePendingStore` con actions de confirmar/rechazar/editar
- `react-native-paper` y componentes como `AutocompleteDropdown` → reusar para la selección de cuenta y la UI de confirmación

---

## Fricciones y limitaciones

- **Android 10+ restringe lectura de SMS:** verificar si el usuario tiene build privado/house antes de planear SMS. En Play Store la permisología es compleja.
- **NotificationListenerService requiere acción del usuario:** no es automático; el usuario debe activar el acceso en ajustes.
- **iOS limita la lectura de notificaciones del sistema:** no hay equivalente a NotificationListenerService para notificaciones de otras apps. En iOS solo se puede leer notificaciones push que llegan a tu propia app.
- **Los bancos cambian sus formatos:** el parser es frágil por naturaleza. Diseñar para que sea fácil añadir nuevos patrones sin reescribir el extractor genérico.
- **Falsos positivos:** cualquier notificación bancaria con un número parecido a un monto puede ser detectada. El filtro `esCandidato` y la confianza ayudan, pero el "duad" es la última línea de defensa.

---

## Referencias

- `references/bank-notification-formats.md` — ejemplos reales de notificaciones por banco mexicano (BBVA, Banamex, Nu, Mercado Pago, Plata, Openbank, RappiCard, NonoCard) usadas para calibrar los regex del parser.
- **Última actualización:** 2026-09-03 — incluye formatos completos, diccionario de palabras clave por categoría (gastos/ingresos) y estándares de detección de montos.
