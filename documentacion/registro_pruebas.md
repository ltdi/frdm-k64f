# Registro de pruebas

PC con Linux 6.8. Horas locales (UTC-3).

## 28/11/2026, placa 1

### USB
- 20:06: aparece `0d28:0204 MBED CMSIS-DAP`; la unidad `MBED` se monta unos segundos y se cae con errores `-71`/`-62`.
- En distintos momentos aparece `15a2:0800 MCU MOUSE + CDC DEMO` (USB del K64F). Hubo errores `-71` también con esa conexión.
- 20:15:14 en adelante: OpenSDA sin errores mientras se hicieron las lecturas por SWD. Más tarde volvieron los cortes.
- 20:59:30: con un cable nuevo se ven las dos conexiones a la vez (OpenSDA en el puerto `1-1`). Se supone que el cable nuevo es el del OpenSDA. No se puede separar el efecto del cable del cambio de puerto, y no se midió estabilidad prolongada.

### Firmware y SWD
- `mbed.htm`: `Version: 0201 Build: Feb 25 2014 16:49:32`. No había `DETAILS.TXT`.
- SWD a 1 MHz: MDM-AP IDR `0x001c0000`, estado `0x0000003a` (sin seguridad; borrado masivo permitido, no ejecutado).
- Configuración de flash en `0x400`: FSEC `0xFE`. Vector inicial: SP `0x1fff2e00`, reset `0x00013a49`.
- Flash leída dos veces, idénticas; SHA-256 `d8e27c281f632ad23eac461c5641dc0fe804d6e9eb7a64dad626d1cb23ffe77c`.

### Programa de fábrica
- Rutas `ftf_mtn_demo_code\...\apps\ftf_oobe`, fecha `Nov 19 2014`, descriptores USB iguales a los observados.
- Desensamblado: `0xb0e2` llama a `0xbd66`, que pasa UART 0 y 230400 a `0xe6a0`; base UART0 `0x4006A000`. No se siguió la configuración de pines.
- A 115200 llegaban pocos bytes ilegibles. A 230400, el menú se lee bien.
- Menú: 1 nivel de burbuja, 2 brújula, 3 USB CDC, 4 detector de metales, 5 cronómetro, 6 ratón por movimiento. Solo se probaron la 1 y la 2.

### Nivel de burbuja (21:07)
- Sin mensajes de error. LED RGB apagado en reposo, rojo hacia un lado y verde hacia los otros tres. La intensidad parece aumentar con el ángulo (sin comprobar). No se revisó en el código cómo asigna los colores.

### Brújula (21:10 a 21:15)
- Primera escucha, 60 s: rumbos entre unos 358,7° y 0,9° (la demo avisa que al principio no están calibrados; no se confirmó cuánto se movió la placa).
- El LED azul se encendió (calibración aceptada).
- Segunda escucha, 40 s: no se guardaron los datos (falla del filtro de análisis).
- Tercera escucha (`capturas/brujula_giro_placa1_2026-11-28.txt`), 1755 lecturas; tiempos aproximados suponiendo ritmo uniforme: estable en unos 40,7° (1 a 21 s), cambios grandes (21 a 30 s), estable en unos 20,6° (31 a 40 s).
- La placa se levantó o inclinó: la prueba no evalúa el magnetómetro por separado ni la precisión.

### Pruebas antes del primer commit (23:37 en adelante)
- `scripts/k64f_swd_ro.py`, ejecutado desde `respaldos/`: copia nueva (en carpeta temporal) idéntica al respaldo, SHA-256 `d8e27c28...ffe77c`.
- `scripts/serie.py`: funciona. Al principio entregó más de 1 MB en pocos segundos (lecturas de brújula y menús repetidos), más de lo posible en vivo a 230400. Después aparecieron respuestas desfasadas (demos que no correspondían a lo enviado). Tras desconectar los dos USB, el arranque y el menú salieron limpios. Causa no comprobada.
- Eco por el USB del K64F (opción 3): 13 de 13 mensajes idénticos.
- Cronómetro (opción 5): el flujo serie avanzó sin cambios visibles; no permitió verificar la respuesta de la demo a los botones. No hubo coordinación fiable entre las pulsaciones y las lecturas por tiempo (incluida una de control); se descartan.
- `scripts/botones_swd.py` (guiado con Enter): se presionó SW3 cuando pedía SW2 y viceversa, según quien hizo la prueba. Corregido ese cruce: **SW2 baja `PTC6`** y **SW3 baja `PTA4`**. Una sola corrida con pulsaciones; antes, sin pulsar, no detectó cambios.
- Con el USB del K64F conectado dejó de responder el ratón del PC y la terminal retenía el teclado; hubo que desconectar USB. Causa no comprobada.

## 29 y 30/11/2026, placa 1: firmware `imu_crudo` y restauración
- Antes de grabar: lectura por SWD idéntica a la copia.
- 23:56: grabado `imu_crudo` copiando el `.bin` a la unidad `MBED`. Lectura por SWD: imagen coincidente, 84 ceros de relleno y el resto en `FF`.
- Recepción de 30 s: 2968 muestras, 0 saltos de secuencia, 0 sobrescrituras detectadas, 1 línea descartada. Datos sin calibrar en `capturas/imu_crudo_placa1_reposo_2026-11-29.csv`.
- 23:59: restaurada la copia completa de 1 MiB por la unidad `MBED`. Antes de reconectar: 28 bytes distintos en las líneas de 16 bytes `0x0000` y `0x0410` (contenido de `imu_crudo`) y puerto serie sin datos.
- 30/11, tras reconectar el USB, sin volver a grabar: flash **idéntica** a la copia, flash sin protección, aparece `15a2:0800` y el menú de fábrica responde al enviar Enter. Causa probable de la diferencia anterior, no comprobada: caché de flash.

## 30/11/2026, placa 1: panel en vivo
- Antes de grabar: solo el USB del OpenSDA y flash idéntica a la copia de fábrica.
- 00:29: grabado `imu_crudo`; imagen leída por SWD coincidente, 84 bytes de relleno en cero. En vivo sin reconectar.
- `panel/panel_imu.py`: unos 20 s observados, 98,4 muestras por segundo, 0 saltos, 0 sobrescrituras, 1 línea descartada.
- 00:32: restaurada la copia completa por la unidad `MBED`. Tras reconectar el USB: flash **idéntica** a la copia, sin protección, y menú de fábrica al enviar Enter. **La placa 1 quedó con el programa de fábrica.** Segunda restauración verificada.
- La prueba en vivo se dio por terminada sin que se informaran observaciones sobre la respuesta al movimiento.

## Pendiente
- Respuesta del panel a movimientos controlados.
- Ethernet y microSD.
- Respuesta de la demo a SW2 y SW3.
- Giro solo sobre la mesa, en pasos de 90°; mejor con un programa que muestre X, Y, Z del magnetómetro.
- Esquemático Rev E3 y guía de usuario de la placa.
