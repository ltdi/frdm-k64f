# Proyectos con RTOS para la FRDM-K64F

28/11/2026

Los proyectos hallados sirven como **punto de partida en tres niveles**, pero ninguno se ejecutó ni se probó en nuestras placas. Solo algunos usan la FRDM-K64F; los demás habría que adaptarlos. **Base** indica lo que dice la fuente. **En la K64F** es una propuesta nuestra.

Antes de reutilizar código hay que revisar su licencia. De los tres repositorios de GitHub leídos, solo TD2-FreeRTOS mostraba una (MIT). De los demás proyectos conviene tomar la idea mientras no se confirme el permiso.

## 1. Prácticas introductorias

El recorrido va de una tarea a una actualización de firmware, agregando **una dificultad por vez**.

| Práctica | Base | En la K64F | Se aprueba cuando |
| --- | --- | --- | --- |
| 1.1 Tareas, retardos y *profiling* | [TD2-FreeRTOS](https://github.com/adricatena/TD2-FreeRTOS): prácticas de Técnicas Digitales 2 (UTN) en ESP32 | portar parpadeo y *profiling* a FreeRTOS | se miden períodos y uso de CPU |
| 1.2 Comunicación entre tareas y consola | el mismo repositorio | colas y consola por UART; después, acelerómetro por I²C | no se pierden mensajes con la carga definida |
| 1.3 Depuración | [Control de acceso](https://github.com/cutignolai/Control-de-acceso-TP4): FRDM-K64F, uC/OS-III, pines de prueba para osciloscopio | puntos de interrupción por SWD y medición con pines; analizar el problema de SysTick que documenta | el grupo explica una falla con evidencia |
| 1.4 Protocolos, uno por vez | [Colección FRDM-K64F](https://github.com/maxmancilla20/FRDM-K64F): sin RTOS y con FreeRTOS; CAN, LIN, Ethernet, MQTT, CoAP | empezar por Ethernet y MQTT; CAN y LIN necesitan transceptores externos | captura y explicación de las tramas |
| 1.5 Bootloader y actualización | [Ejemplo SMP de Zephyr](https://docs.zephyrproject.org/latest/samples/subsys/mgmt/mcumgr/smp_svr/README.html): usa MCUboot y trae comandos para `frdm_k64f` | actualizar por puerto serie; después, por UDP | la versión nueva arranca y una imagen inválida se rechaza |

**Diseño de un bootloader propio (propuesta):** después de 1.5, mapa de memoria, tabla de vectores, verificación por CRC y salto a la aplicación. El CRC detecta corrupción, pero no autentica la imagen.

**Riesgo antes de grabar:** en los Kinetis, los bytes `0x400` a `0x40F` configuran la protección de la flash. Un valor erróneo puede proteger el chip. Si además deshabilita el borrado masivo, el depurador no puede borrarlo (manual de referencia K64P144M120SF5RM). Hay que revisar esos bytes en cada binario y haber probado la restauración. La placa 1 tenía `FSEC = 0xFE`, sin protección.

## 2. Nivel académico avanzado

Aquí se evalúa que el grupo **justifique y mida sus decisiones**, además de que el sistema funcione.

| Proyecto | Base | Objetivo pedagógico y desafío en la K64F | Evidencia |
| --- | --- | --- | --- |
| 2.1 Control de acceso | [FRDM-K64F con uC/OS-III](https://github.com/cutignolai/Control-de-acceso-TP4), parcial: la nube está sin implementar | semáforos, colas y esperas múltiples; completar la nube por Ethernet. Requiere lector, *display* y *encoder* | pruebas de estados y de caída de la red |
| 2.2 Espectrograma y filtros | [Trabajo en RIA, 2019](https://ria.utn.edu.ar/handle/20.500.12272/5049): FreeRTOS, FFT y filtros; el resumen no nombra el micro | muestreo y plazos de tiempo real; ADC, DMA y FFT, con visualización en la PC | tiempo de cálculo, muestras perdidas y comparación con una señal conocida |
| 2.3 Robot seguidor de línea con PID | [Trabajo en RIA, 2024](https://ria.utn.edu.ar/handle/20.500.12272/12761): ESP32, FreeRTOS e interfaz web ([otro registro similar](https://ria.utn.edu.ar/handle/20.500.12272/12057)) | separar control y comunicación. Requiere sensores, motores, potencia y una web servida por Ethernet o un enlace inalámbrico externo | período de control y error, con y sin tráfico |
| 2.4 Integración de protocolos | [Colección FRDM-K64F](https://github.com/maxmancilla20/FRDM-K64F): protocolos probados por separado; integración en curso | prioridades, recursos compartidos y diagnóstico; integrar primero dos | prueba de carga y recuperación ante fallas |

**Secuencia de trabajo:** cada grupo declara sus requisitos y predice los tiempos, mide, y explica las diferencias. Una falla provocada a propósito, como una inversión de prioridades, permite evaluar el razonamiento y no solo el resultado.

En la FRC, la página de la electiva [Software en Tiempo Real](https://dptoelectronica.frc.utn.edu.ar/electronica/materia/52-software-en-tiempo-real/) nombra uC/OS-III y FreeRTOS. Podría ser un destino para estos proyectos, a confirmar con la cátedra.

## 3. Nivel profesional

En este nivel, el proyecto parte de **un usuario y requisitos medibles**. La FRDM-K64F sirve como plataforma de prototipado; un producto requeriría además diseño de hardware, validación y, según su uso, certificación.

| Proyecto | Base | Prototipo posible con la K64F | Qué falta resolver |
| --- | --- | --- | --- |
| 3.1 Instrumento potenciostático | [Tesis de grado en RIA, 2022](https://ria.utn.edu.ar/handle/20.500.12272/12240): LPC1769, FreeRTOS, USB, aplicación de PC y tres electrodos | portar adquisición, generación de señal y comunicación | etapa analógica, calibración e incertidumbre |
| 3.2 Modernización de una interfaz heredada | [Tesis de grado en RIA, 2025](https://ria.utn.edu.ar/handle/20.500.12272/13107): señales sincrónicas a digitales con NUCLEO-F429ZI, para consolas de control de barcos. Menciona FreeRTOS; no revisamos cómo lo usa | nodo de adquisición con salida por Ethernet | leer el trabajo completo, acondicionamiento, aislación y ensayos |
| 3.3 Actualización remota de equipos | [Ejemplo SMP de Zephyr](https://docs.zephyrproject.org/latest/samples/subsys/mgmt/mcumgr/smp_svr/README.html): MCUboot y transporte UDP | extender la práctica 1.5 a un nodo en red | claves y firma, control de acceso, vuelta a la versión anterior y cortes de energía |
| 3.4 Monitor de vibraciones (idea propia, no sale de los proyectos hallados) | requisitos a definir con un usuario | muestreo, FFT, registro en microSD y alertas por MQTT | probar Ethernet y microSD; verificar si el sensor alcanza |

**Cuatro controles para avanzar** (propuesta):

1. **Requisitos:** usuario, alcance, límites y criterios de aceptación con números.
2. **Viabilidad:** periféricos críticos probados, riesgos y licencias revisados.
3. **Prototipo:** ensayos de fallas, funcionamiento prolongado y recuperación.
4. **Entrega:** firmware reproducible, documentación, costos y pendientes.

Para proyectos finales, la [página de la FRC](https://dptoelectronica.frc.utn.edu.ar/electronica/proyectos-finales/) pide además aspectos legales, económicos y socioambientales, junto con diseño, simulación y prototipo. Ningún prototipo de esta lista debe conectarse a personas ni a un sistema en servicio sin la validación correspondiente.

## Fuentes y alcance

Cada proyecto enlaza su fuente en la tabla. De los trabajos de RIA se leyeron el resumen y los datos de la ficha, no el texto completo; de GitHub, el README, no el código. No es una revisión exhaustiva: la búsqueda en [RIA](https://ria.utn.edu.ar) halló 5 registros con FreeRTOS en título, resumen, descripción o palabras clave. El del espectrograma es de 2019 y los dos del robot parecen describir el mismo desarrollo.

El mapa de la protección de flash sale del [manual de referencia de NXP](https://www.nxp.com/webapp/Download?colCode=K64P144M120SF5RM) (copia local). Las adaptaciones, criterios de evaluación y controles son propuestas sin ensayar. En las placas del LTDI todavía no se probaron la grabación de programas propios, Ethernet ni microSD.
