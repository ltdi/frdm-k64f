# Propuestas de prácticas y proyectos

Son propuestas sin implementar. El soporte de cada periférico depende de la versión de Zephyr o del SDK y no se confirmó para las actuales.

| Nivel | Práctica | Qué se aprende |
|---|---|---|
| 1 | LED RGB y botones, primero por registros y luego con SDK | GPIO, interrupciones, temporizadores |
| 2 | Inclinómetro y detector de golpes con el FXOS8700 | I²C, interrupciones, filtrado; verificación con analizador lógico |
| 3 | Registrador de vibraciones en microSD | SDHC, DMA, FAT, buffers |
| 4 | Tareas de muestreo, escritura y consola en FreeRTOS | colas, prioridades, variaciones de tiempo |
| 5 | Eco UDP/TCP y servidor web con lwIP o Zephyr | Ethernet, sockets, Wireshark |
| extra | Calibración de la brújula e interferencias magnéticas | calibración, registro y comparación de datos |

**Proyecto integrador:** red de monitoreo de vibraciones. Tres nodos miden, guardan en microSD y publican por MQTT; el cuarto muestra alarmas y un PC hace de broker, todo a través de un switch. Si una placa falla, se reduce el número de nodos.

**Herramientas sugeridas:** FreeRTOS con MCUXpresso para el trabajo de bajo nivel y Zephyr (placa `frdm_k64f`) para el proyecto de red. No se recomienda basar un curso nuevo en Mbed OS, por el fin de soporte anunciado por Arm para 2026.
