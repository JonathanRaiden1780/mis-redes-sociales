# Formatos de notificaciones bancarias mexicanas

Usar estos ejemplos para calibrar los regex del parser `parseoDeNotificaciones`.

## BBVA

Formatos comunes:
- "Realizaste una compra por $1,234.50 MXN en COMERCIO XYZ con tarjeta ****1234"
- "Cargo de $500.00 MXN en OXXO - Referencia: 123456"
- "Tu saldo cambió a $2,345.67 - Transferencia recibida $1,000.00"
- "Retiro de cajero $200.00 - Saldo disponible $1,845.67"

Patrones clave: `BBVA`, `tarjeta bbva`, `compuadulto`, `bbva mobile`

## Banamex (Citibanamex)

Formatos comunes:
- "Alerta Banamex: Cargo de $500.00 MXN en OXXO"
- "Compra realizada por $1,234.56 con tu tarjeta ****5678"
- "Transferencia de $3,000.00 recibida de Juan Pérez"

Patrones clave: `Banamex`, `Citibanamex`, `Citi`, `tarjeta citi`, `AMEX`

## Nu (Nubank)

Formatos comunes:
- "Movimiento de $350.00 MXN en COMERCIO"
- "Recibiste $2,800.00 de transferencia - Nómina mensual"
- "Pago de $150.00 procesado - Tarjeta ********1234"

Patrones clave: `Nu`, `nubank`, `nu caja`, `negocio`

## MercadoPago

Formatos comunes:
- "Se cargo $150.00 en COMPRA MP - Amazonia"
- "Recibiste $200.00 MXN de Juan Pérez"
- "Saldo disponible $450.00 - Transferencia recibida $50.00"

Patrones clave: `MercadoPago`, `mercado pago`, `MP.io`, `mp.io`, `Cuenta Mercado`

## Plata (Fin.click)

Formatos comunes:
- "Cargo de $250.00 en SPACES - Recorrido completo"
- "Recibiste $1,000.00 de transferencia - Pago recibido"
- "Movimiento de $89.90 en Spotify Premium"

Patrones clave: `Plata`, `Fin.click`, `finclick`, `cupcake`

## Openbank

Formatos comunes:
- "Realizado pago de $180.00 en MERCADO LIBRE"
- "Transferencia de $500.00 recibida de Juan García"
- "Cargo de $75.00 en gasolinera - SALDO: $2,345.67"

Patrones clave: `Openbank`, `open.bank`, `open?b?.i?.c?.i?.a`

## RappiCard

Formatos comunes:
- "Cargo de $85.00 en RAPPI EXPRESS - Rappi"
- "Recibiste $250.00 - Pago recibido"
- "Tarjeta RappiCard cargo de $45.00 en tienda"

Patrones clave: `RappiCard`, `rappi`, `tarjeta rappi`

## NonoCard (Moni)

Formatos comunes:
- "Movimiento de $45.00 en SPHERE CASA"
- "Recibiste $300.00 de transferencia - Pago recibido"
- "Tarjeta Moni cargo de $12.50 en cafeteria"

Patrones clave: `NonoCard`, `nono`, `moni`, `nonocard`

## Diccionario de palabras clave por categoría

### Gastos
- `cargo`, `compra`, `gasto`, `retiro`, `saque`, `debito`, `pago`, `señalado`, `señala`, `señal`, `anulacion`, `anulado`, `odegratio`, `emision`, `periodicidad`, `corte`, `tarjeta`, `mpg`, `mp`, `mpago`, `mercadopago`, `autorizacion`, `movimiento de salida`, `abono negativo`, `saldo-`, `saldo menor`, `mobiliario`, `lantera`, `refil`, `recargas?`, `consignacion.*salida`, `transaccion negativa`, `egreso`

### Ingresos
- `deposito`, `ingreso`, `recibo`, `transferencia.*entrada`, `transferencia recibida`, `ingreso`, `abono`, `adelanto`, `nomina`, `pagare`, `adeudo`, `señalado.*deposito`, `confirmacion.*recibido`, `recibiste`, `recibido`, `transferencia.*recibida`, `entrada`

### Formatos de monto
- `$1,234.56` (EE.UU.)
- `$1.234,56` (LatAm)
- `$ 1 234.56` (con espacios)
- `$1234.56` (sin separadores)
- `monto: $500.00`
- `importe: $250`

## Estructura base de notificaciones

Todos los bancos mexicanos comparten estructura base:

- Cabecera con nombre del banco (`BANCO:`)
- Verbo que indica la acción (`Realizaste` / `Cargo` / `Compra` / `Recibiste` / `Abono` / `Depósito` / `Movimiento`)
- Monto en formato `$dddd,dd MXN`
- Comercio o concepto (`en COMERCIO #1234`, `por CONCEPTO`)
- (Opcional) Últimos dígitos de tarjeta (`****1234`)
- (Opcional) Saldo actual después del movimiento

El parser debe ser tolerante a variaciones de palabras, pero exigente en:
1. Presencia de nombre de banco (para detectar el banco)
2. Presencia de monto (`$dddd,dd` o `$ dddd,dd` o secuencia numérica con dos decimales)

Si falta el monto, no es una transacción parseable (podría ser una alerta de saldo, consulta, etc.).