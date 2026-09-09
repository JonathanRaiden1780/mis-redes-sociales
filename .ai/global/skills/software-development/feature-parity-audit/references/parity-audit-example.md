# Finanzeasy (Angular) vs FinanzeasyReact (React)

## Ubicación

- Angular: `/home/jonathanh/proyectos/Finanzeasy`
- React: `/home/jonathanh/proyectos/FinanzeasyReact`
- Ambos registrados en AIEP: `Projects/AI-Engineering-Platform/projects/Finanzeasy` y `.../FinanzeasyReact`.

## Dependencias clave

Angular (package.json): Angular 17, Ionic 7, Capacitor 5, Supabase, chart.js, jspdf, xlsx, html2canvas.

React (package.json): React Native 0.81 + Expo 54, Supabase, Firebase, expo-notifications, expo-local-authentication, expo-background-fetch, expo-sqlite, zustand, react-native-paper, react-native-gifted-charts.

## Matriz de paridad (núcleo financiero)

- Cuentas: Par (account.service.ts vs accountService.ts)
- Transacciones: Par (transaction.service.ts vs transactionService.ts + financeStore)
- Categorías: Par (implícito en Angular vs categoryService.ts + financeStore en React)
- Presupuestos: React más atrás (budget.service.ts en Angular vs inline en stores en React)
- Préstamos: Par (loan.service.ts vs loanService.ts)
- Inversiones: Par (investment.service.ts vs investmentService.ts)
- Deudas: Par (debt.service.ts vs debtService.ts)
- Recurrencia: Par (recurring.service.ts vs recurringService.ts)
- Metas de ahorro: Par (savings-goal.service.ts vs goalService.ts)
- Divisas: Par (currency-converter.service.ts vs currency.ts + loanUtils.ts)
- MSI/calculadoras: Par (msi-calculator.service.ts vs msiCalculator.ts + loanUtils.ts)
- Supabase: Par (supabase.service.ts vs supabase.ts + offline.ts, React offline-first)
- Gamificación: React más simple (gamification.* + gamification-advanced.* en Angular vs gamificationService.ts en React)
- Comunidad: Par (community.service.ts vs communityService.ts)
- Reportes: Par (report.service.ts vs reportService.ts)
- Backup: Par (backup.service.ts vs backupService.ts)
- Trip: Par (trip.service.ts vs tripService.ts)
- Demo: Par (demo.service.ts vs demoService.ts)
- Open Banking: Par conceptual (sin backend real en ninguno)

## Características exclusivas de Angular

- OCR de recibos: `ocr.service.ts`, `ocr-server.service.ts`
- Gamificación avanzada: `gamification-advanced.service.ts`
- Widgets nativos: `native-widget.service.ts`
- Traducción con JSON por locale: `translation.service.ts` + `i18n/es.json`, `i18n/en.json`
- Export: `excel-export.service.ts`, `csv-export.service.ts`, `jspdf` en package.json
- PWA: `pwa.service.ts` (beforeinstallprompt + online/offline)
- Recordatorios inteligentes: `smart-reminder.service.ts`
- Notificaciones avanzadas (detección de gasto inusual, logros, resumen semanal): `advanced-notification.service.ts`
- i18n de Angular (extract-i18n en angular.json)

## Características exclusivas de React (nuevo)

- Push notifications reales (Firebase + expo-notifications): `pushNotificationService.ts`
- Detección automática de notificaciones bancarias (parseo de SMS/push): `notificationDetectionService.ts` + `pendingService.ts` + `pendingStore.ts` + `PendingTransactionsScreen.tsx`
- Biométrica nativa: `expo-local-authentication` + `biometricService.ts`
- Offline-first con cola de sync explícita: `offline.ts`
- Autenticación Firebase (Angular parece usar solo Supabase)

## Veredicto

No están a la par en todas las capas. El núcleo financiero (cuentas, transacciones, préstamos, inversiones, deudas, presupuestos, recurrencia, metas) está alineado. Angular es más maduro en servicios extra-financieros (OCR, widgets, PWA, gamificación avanzada, familia, traducción, IA). React tiene ventaja en lo nativo móvil (push, biométrica, background, offline, detección de notificaciones bancarias).

## Estado de compilación verificado en sesión

- Angular: `pnpm run lint` → 0 errores ("All files pass linting").
- React: `pnpm run lint` → 0 errores, 165 warnings preexistentes. `pnpm run test` → 13 suites, 116 tests pasados.
- React integración de detección de notificaciones: pantalla `PendingTransactionsScreen` agregada al `RootStack` en `AppNavigator.tsx` con `headerShown: false`. `RootStackParamList` y `MainTabParamList` creados en `src/types/index.ts`.
