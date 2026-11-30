# imu_crudo: datos crudos del FXOS8700CQ

Firmware bare-metal que envía acelerómetro y magnetómetro por el puerto serie del OpenSDA, para ensayar filtros en la PC.

**Estado (29/11/2026): compila con GNU Arm Embedded 10-2020-q4 (`-Wall -Wextra -Werror`) y la imagen de 3500 bytes pasa `verificar_imagen.py` (`0x400-0x40F` = `FF`×12 `FE FF FF FF`; SP `0x20030000`, reset `0x00000415`).**

**Probado en la placa 1 (29/11/2026):** grabado por la unidad `MBED`; la imagen leída por SWD coincidió (la interfaz completó con 84 ceros el último bloque de 512 bytes; el resto quedó en `FF`). En 30 s el receptor guardó 2968 muestras, sin saltos de secuencia ni sobrescrituras detectadas, con 1 línea descartada; 98,4 Hz según el reloj nominal del micro y unos 99 Hz según la PC. Después se [restauró el programa de fábrica](../../respaldos/RESTAURAR.md). **No se probó que el verificador rechace una imagen errónea.**

## Revisión contra la documentación (29/11/2026)

Manual de referencia Rev. 5 (texto de la Rev. 4 y anexo). En lo revisado **no se encontraron diferencias que obliguen a cambiar el código**. Es una revisión de lectura, no un ensayo.

| Tema | Comprobado |
| --- | --- |
| SIM | direcciones de `SCGC4` y `SCGC5`; bits UART0 (10), I2C0 (6), PORTB (10) y PORTE (13) |
| Pines | PTB16/PTB17 en ALT3 (UART0 RX/TX); PTE24/PTE25 en ALT5 (I2C0 SCL/SDA); campos `MUX` y `ODE` del `PCR` |
| GPIOE | direcciones de `PSOR`, `PCOR`, `PDIR` y `PDDR` |
| UART0 | direcciones; bits `TE`, `TDRE`; campos `SBR` y `BRFA`; fórmula de velocidad |
| I2C0 | direcciones; bits de `C1` y `S` (banderas que se borran escribiendo 1); divisor `0x14` = 80; cambio de modo antes de leer el último byte |
| Watchdog | direcciones, claves, límite de 20 ciclos, ventana de 256 y valor de reinicio de `STCTRLH` (`0x01D3`; se escribe `0x01D2`) |
| Relojes | FEI es el modo inicial y con factor 640 da 20,97 MHz; con `LPBOOT` = 1 los divisores son 1 (núcleo y bus) y 2 (flash) |
| Memoria | SRAM_U de 192 KB desde `0x20000000`; última interrupción 85 (vector en `0x194`) |
| Flash | posiciones de la configuración; `FSEC` `0xFE`: sin seguridad, borrado masivo habilitado, acceso por clave deshabilitado |
| Anexo de la Rev. 5 | sus cambios tratan FlexBus, SDHC y USB: no afectan a este código |

El [datasheet del K64F](https://www.nxp.com/docs/en/data-sheet/K64P144M120SF5.pdf) indica para la frecuencia ajustada del FLL una desviación total típica de ±0,5 % y máxima de ±2 %. Esa incertidumbre pasa a las marcas de tiempo.

**No cubierto por esta revisión:** registros DWT (son del núcleo ARM y no se contrastaron con documentación de ARM); errata del silicio (no consultada); conexionado y resistencias de *pull-up* de la placa (esquemático no consultado).

## Qué hace

- Sensor en modo híbrido a 100 Hz nominales, ±2 g, bajo ruido, alta resolución y sobremuestreo magnético máximo.
- Autocalibración magnética apagada: los datos salen sin corrección de offset.
- UART0 a 230400 8N1. Reloj posterior al reinicio (20,97152 MHz nominales, con referencia interna): la marca de tiempo **no es de precisión**.
- Sin SDK ni interrupciones. No usa el USB del K64F: alcanza con el cable del OpenSDA.

## Tramas

Cada línea termina en `*HH`, el XOR de los caracteres anteriores.

| Trama | Campos |
| --- | --- |
| `I` | secuencia, ciclos del micro, sobrescrituras detectadas en el sensor, ax, ay, az, mx, my, mz (cuentas) |
| `#` | `imu_crudo`, versión, nombre, valor (reloj, escalas y errores) |

Escalas: 4096 cuentas por g; 10 cuentas por µT.

## Compilar

Necesita `arm-none-eabi-gcc`, `make` y `python3`.

```bash
make
```

`make` genera `build/imu_crudo.bin` solo si `verificar_imagen.py` aprueba la configuración de flash y los vectores.

## Configuración de flash

`startup.c` fija los bytes `0x400` a `0x40F` como se leyeron en la placa 1: todo `0xFF` salvo `0x40C = 0xFE`. **Un valor erróneo puede proteger el chip. No grabar una imagen que no pase la verificación.**

## Antes de grabar

- Grabar **reemplaza el programa de fábrica**.
- La copia de la flash de la placa 1 es local (no está en git). Restauración probada dos veces: ver el [procedimiento](../../respaldos/RESTAURAR.md).
- Revisar el resultado de la compilación y decidir expresamente la grabación.

## Captura de ejemplo

[`imu_crudo_placa1_reposo_2026-11-29.csv`](../../documentacion/capturas/imu_crudo_placa1_reposo_2026-11-29.csv): datos **sin calibrar**; no se controló que la placa estuviera quieta. Media de |a| 1,068 g y de |m| unos 150 µT, demasiado alta para tomarla como campo terrestre (causa no determinada). En el 24 % de las muestras los tres ejes magnéticos repiten el valor anterior.

## Recibir (después de grabar)

```bash
python3 ../../scripts/recibir_imu.py captura.csv 30
```

## Fuentes

- [Hoja de datos FXOS8700CQ, Rev. 8](https://www.nxp.com/docs/en/data-sheet/FXOS8700CQ.pdf): registros y escalas.
- [Manual de referencia K64](https://www.nxp.com/webapp/Download?colCode=K64P144M120SF5RM): watchdog, divisor I²C y relojes.
- Zephyr, [placa](https://github.com/zephyrproject-rtos/zephyr/blob/main/boards/nxp/frdm_k64f/frdm_k64f.dts) y [pines](https://github.com/zephyrproject-rtos/zephyr/blob/main/boards/nxp/frdm_k64f/frdm_k64f-pinctrl.dtsi): dirección `0x1D`, I2C0 en PTE24/PTE25 y UART0 en PTB16/PTB17. El esquemático Rev E3 no se consultó.
