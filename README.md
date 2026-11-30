# frdm-k64f: relevamiento de las placas NXP/Freescale FRDM-K64F (LTDI – UTN)

Cuatro FRDM-K64F Rev D (700-28163, esquemático SCH-28163 Rev E3), recibidas y nunca usadas. Objetivo: revisar su estado y buscarles uso en docencia. Estado al **30/11/2026**: revisada **una** placa; las otras tres están en la universidad, sin verificar.

## Resultado de la placa 1

| Parte | Resultado |
|---|---|
| OpenSDA | interfaz **mbed 0201** (compilada el 25/02/2014); no es DAPLink. Hubo cortes USB (error -71); funcionó estable en los tramos observados |
| MCU por SWD | responde; DP IDCODE `0x2ba01477`, CPUID `0x410fc241`, SIM_SDID `0x62001348` |
| Protección de la flash | **no protegida** (MDM-AP `0x3a`, FSEC `0xFE`) |
| Programa cargado | demo de fábrica de Freescale (`ftf_oobe`, 19/11/2014); ocupa los primeros 80 KiB |
| Copia de la flash | 1 MiB en `respaldos/`; dos lecturas idénticas. **Restauración probada dos veces** ([procedimiento](respaldos/RESTAURAR.md)) |
| Menú serie (OpenSDA) | funciona a **230400 baudios**, UART0 según el desensamblado |
| LED RGB | rojo, verde y azul observados |
| Acelerómetro | responde en el nivel de burbuja (LED apagado en reposo; rojo hacia un lado y verde hacia los otros tres). Que la intensidad aumente con el ángulo: parece, sin comprobar |
| Brújula | calibración aceptada (LED azul); el rumbo responde al movimiento. Como la placa se levantó o inclinó, **el magnetómetro no quedó verificado por separado** |
| USB del K64F | el PC lo reconoce (`15a2:0800`); en la opción 3 devolvió idénticos 13 de 13 mensajes |
| Botones | responden en el pin: SW2 en `PTC6` y SW3 en `PTA4`, leídos por SWD. La respuesta de la demo a los botones no quedó verificada |
| Ethernet, microSD | sin probar |
| Firmware propio (29/11) | [`imu_crudo`](firmware/imu_crudo/README.md) grabado y probado: acelerómetro y magnetómetro crudos por UART; después se restauró el de fábrica. El 30/11 se volvió a grabar para el panel en vivo y se restauró otra vez |

## Carpetas

| Carpeta | Contenido |
|---|---|
| `datasheets/` | [índice con enlaces a los PDF de NXP/Freescale](datasheets/README.md) (datasheet, manual de referencia, errata, notas de aplicación); los PDF no se versionan |
| `documentacion/` | inventario de placas, registro de pruebas, propuestas para docencia, [aplicaciones y demanda](documentacion/aplicaciones_y_demanda.md) y capturas |
| `firmware/` | `imu_crudo`: firmware bare-metal de datos crudos |
| `panel/` | [panel local en vivo](panel/README.md) para esos datos (también repite capturas sin placa) |
| `scripts/` | `recibir_imu.py` (recibe esos datos), `kalman_imu.py` (ensayo del filtro en la PC; usa NumPy), `k64f_swd_ro.py` (diagnóstico y copia por SWD), `serie.py` (menú serie), `botones_swd.py` (prueba de SW2 y SW3) y `conteo_repositorios.py` |
| `respaldos/` | copias de la flash, con `SHA256SUMS` |

Las fuentes externas están en [`FUENTES.md`](FUENTES.md).

## Estudios y propuestas

| Documento | Contenido |
|---|---|
| [aplicaciones_y_demanda](documentacion/aplicaciones_y_demanda.md) | carreras, cátedras de la FRC, placas comparables, trabajos y empleo |
| [proyectos_rtos](documentacion/proyectos_rtos.md) | proyectos con RTOS en tres niveles |
| [odometria_y_fusion](documentacion/odometria_y_fusion.md) | odometría y fusión sensorial |
| [ranking_proyectos](documentacion/ranking_proyectos.md) | seis proyectos, ranking y aplicaciones |
| [software_laboratorio](documentacion/software_laboratorio.md) | requisitos de las PC: perfiles, bare-metal y prueba de aceptación |
| [practica_kalman](documentacion/practica_kalman.md) | práctica: ruido y retraso de un filtro de Kalman con datos de la placa |

Los cuatro últimos son copias en Markdown, tomadas el 28/11/2026, de documentos que se editan en línea: los cambios posteriores no se sincronizan.

## Revisar otra placa

Conectar **una sola** por el micro-USB del OpenSDA (debe aparecer `0d28:0204`). Anotar la versión que figura en `mbed.htm` o `DETAILS.TXT`. Desde `respaldos/`:

```bash
python3 ../scripts/k64f_swd_ro.py --dump flash_placa2_SERIAL.bin
```

```bash
sha256sum flash_placa2_SERIAL.bin
```

Reemplazar `SERIAL` por el número de serie USB. Si el SHA-256 coincide con el de la placa 1, el MiB de flash es idéntico. Si no coincide, no implica una falla. Después, abrir el menú serie (envía un Enter):

```bash
python3 ../scripts/serie.py '\r' 5
```

Para probar los botones (avanza con Enter; usa solo el USB del OpenSDA y necesita la demo de fábrica):

```bash
python3 ../scripts/botones_swd.py
```

## Precauciones

- Conectar el USB del K64F **solo para probarlo**: la demo se presenta también como un ratón. En una sesión el ratón del PC dejó de responder con ese cable conectado y hubo que desconectar el USB; no se comprobó que la placa fuera la causa.
- El puerto serie del OpenSDA llegó a entregar datos viejos, repetidos o desfasados después de mucho tiempo de salida sin leer. Desconectar los dos USB unos 10 s lo normalizó. La causa no se comprobó.
- `k64f_swd_ro.py` no reinicia ni detiene el procesador, no escribe memoria del MCU y no escribe en el MDM-AP; sí configura registros de depuración para poder leer. Si la flash está protegida, se detiene. Usa `/dev/hidraw*`: en el PC usado, el acceso lo daba una regla udev de J-Link; en otro puede faltar el permiso.
- **pyOCD** (0.46.1, instalado con `pipx`) no veía la sonda por falta de permiso USB. Si se usa, agregar `-O auto_unlock=false`: en Kinetis protegidos puede borrar toda la flash al conectar.
- No copiar archivos `.bin` a la unidad `MBED` sin haber respaldado: puede reemplazar el programa.
- No actualizar el OpenSDA sin la imagen y el procedimiento oficiales para esta placa (no se obtuvieron) y sin una conexión USB estable.
- Ethernet: según la errata, dos FRDM-K64F conectadas directamente entre sí pueden no enlazar (revisiones anteriores; no consta en cuál se corrigió). Usar un switch. Evitar `PTA0` (J2, pin 2) hasta revisarlo en el esquemático: es el reloj de SWD.

## Licencia y uso

Material preparado para uso educativo en una universidad pública. Los scripts y la documentación propios se publican bajo **GPL-3.0** (ver [`LICENSE`](LICENSE)), la misma licencia elegida para `galileo-plc`.

La GPL-3.0 **no cubre** el material de terceros: los PDF de NXP/Freescale de `datasheets/` ni el firmware copiado en `respaldos/`. Sus derechos pertenecen a sus titulares y ambos quedan fuera de git (ver `.gitignore`). El uso educativo no implica por sí solo permiso para redistribuirlos.
