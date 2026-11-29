# Aplicaciones para las FRDM-K64F: carreras, cátedras y demanda en Argentina

Relevamiento del 28/11/2026. Es exploratorio: no es un censo de carreras, empleos ni trabajos finales.

Marcas de origen: **[O]** documento o página oficial leído · **[B]** resumen de un buscador, sin abrir la fuente · **[E]** repositorios de estudiantes (indicio) · **[G]** conocimiento general, sin verificar en este relevamiento.

## Conclusión

1. **Mejor encaje: Técnicas Digitales II (FRC)**. Pide arquitectura ARM, periféricos, comunicación serie y un trabajo final con RTOS.
2. **Siguientes:** Informática II, Software en Tiempo Real y Técnicas Digitales III (adquisición, DSP, redes, Modbus, MQTT).
3. **Cómo presentarla:** como plataforma ARM Cortex-M4 con Ethernet para aprender RTOS y redes. En la muestra de empleo se nombran ARM Cortex, FreeRTOS y Ethernet/TCP-IP; **ningún aviso leído nombra NXP ni Kinetis**, y no apareció Kinetis/FRDM en los metadatos de RIA ni RDU.
4. **Escala:** con cuatro placas (una revisada) sirven para puestos de laboratorio, electivas y proyectos, no para equipar individualmente una comisión.

## 1. Carreras relevadas

| Universidad / carrera | Qué se encontró | Origen |
|---|---|---|
| UTN FRC, Ingeniería Electrónica | planificaciones por cátedra (sección 2) | O |
| UNT (FACET), Sistemas con Microprocesadores | NXP **LPC4337 / EDU-CIAA**, Cortex-M4, ensamblador, interrupciones; sin RTOS en esa materia. La página no nombra la carrera; el plantel figura en Ing. Electrónica según una búsqueda | O / B |
| UNC (FCEFyN), Electrónica Digital III | proyectos finales sobre **LPC1769**; no se encontró el programa oficial | E |
| UNCuyo, Ing. Mecatrónica | "Microcontroladores y Electrónica de Potencia" (MEC414): registros, C, SPI y proyecto mecatrónico; no se identificó la placa. El PDF no se pudo abrir | B |
| UNSL, Ing. Mecatrónica | incluye Microcontroladores y Sistemas Embebidos; contenidos no leídos | B |
| UNER, Ing. Mecatrónica y Bioingeniería | mecatrónica con "Sistemas Mecatrónicos I y II"; además hay Especialización en Sistemas Embebidos (posgrado). No se identificaron placas | B |
| UNSJ, Bioingeniería | electrónica, instrumentación y control; placa no identificada | B |
| UBA, Bioingeniería | electivas con orientación en robótica, instrumentación y nanotecnología | B |
| ITBA, Bioingeniería | Instrumentación Biomédica I y II, procesamiento de señales | B |
| UNC, Favaloro, UNAHUR (Biomédica) | hay planes publicados; no se identificó contenido de microcontroladores | B |
| Robótica | no apareció una ingeniería de grado con ese nombre en universidades nacionales (no prueba que no exista). La UNL tiene una tecnicatura en Automatización y Robótica | B |

Según una fuente de la UBA citada por el buscador, hay trece universidades con Bioingeniería o Ing. Biomédica [B].

## 2. UTN FRC, Ingeniería Electrónica

| Cátedra | Lo que dice la fuente | Práctica posible con la K64F | Falta o límite |
|---|---|---|---|
| **Informática II** (planificación 2026) [O] | C en microcontroladores, E/S y UART por registros, comunicación con la PC (termios en Linux). Un apunte de la bibliografía usa Arduino | GPIO y UART por registros; programa de PC que hable con la placa (`scripts/serie.py` es un ejemplo con termios) | se leyeron solo los fragmentos pertinentes |
| **Técnicas Digitales I** [O, página] | HDL y proyecto final con FPGA | poco encaje | |
| **Técnicas Digitales II** (desde 2024, nivel 4) [O] | arquitectura ARM (incluye ARM en FPGA), A/D y D/A, GPIO, ADC, timers, watchdog, RTC, PWM, UART, SPI, I²C, tiempo real; trabajos con Raspberry Pi y **trabajo final con RTOS** | periféricos y FreeRTOS; FXOS8700 por I²C; analizador lógico | el ensamblador de Cortex-M4 es Thumb; comparar con la variante ARM que use la cátedra [G]. Para I²C en conectores, ver errata |
| **Técnicas Digitales III** (nivel 5) [O] | instrumentación virtual y SCADA, adquisición, navegación inercial *strap-down*, FIR/IIR, FFT, punto fijo y flotante, C con normas de calidad, HDL, TCP/IP, Modbus, Profibus, Profinet, MQTT; grupos de tres y proyecto final | nodo Modbus TCP o MQTT; filtros y FFT; instrumento virtual con la PC | la placa **no tiene giróscopo** [G]: *strap-down* requiere uno externo. No reemplaza la parte de FPGA; Profibus y Profinet requieren hardware o pilas específicas [G] |
| **Software en Tiempo Real** (electiva) [O, página] | RTOS; nombra uC/OS-III y FreeRTOS | colas, semáforos, prioridades, medición de latencias | el PDF de la planificación da error 404 |
| **Fundamentos de Robótica Móvil** (electiva, desde 2025) [O] | Python, ROS, Gazebo, sensores, fusión sensorial, PID; recursos: IDE de Arduino con bibliotecas para **STM32** | nodo de bajo nivel (PID, sensores) enlazado a la PC por serie o UDP | no se verificó micro-ROS en FRDM-K64F; faltan giróscopo, encoders y etapa de potencia |
| **Bioelectrónica** (electiva) [O] | instrumentación biomédica, biopotenciales (ECG, EMG, EEG), transductores; no nombra microcontroladores | digitalización y filtrado de señales **simuladas** o de bases de datos | requiere etapa analógica externa. **No conectar personas** a un montaje no certificado ni aislado; no es un equipo médico |
| **Proyecto Final** [O, página] | ejemplos publicados en 2026: un respirador AMBU con **ESP32**, un lector RFID y un sistema de visión | registrador de vibraciones, nodo industrial, adquisición en red | |

El departamento lista además Técnicas Digitales IV, Sistemas de Control, Control de Procesos, Medidas Electrónicas I y II, Visión por Computadoras y materias de comunicaciones. De Técnicas Digitales IV solo se vio la página (CPLD, FPGA, SoC); las demás no se leyeron.

## 3. Placas comparables

| Placa | Micro | Memoria (flash / RAM) | Red integrada | Presencia académica hallada | Origen de las especificaciones |
|---|---|---|---|---|---|
| **FRDM-K64F** | Cortex-M4F, 120 MHz | 1 MB / 256 KB | Ethernet | no hallada en FRC, RIA ni RDU (búsqueda parcial) | datasheet; placa |
| EDU-CIAA-NXP | LPC4337, M4 + M0, 204 MHz | 1 MB / 136 KB | sin conector Ethernet [G] | UNT; trabajos en FIUBA (CESE) y UNLP | chip: B |
| LPCXpresso LPC1769 | Cortex-M3, 120 MHz | 512 KB / 64 KB | el chip tiene MAC; la placa requiere PHY externo | UNC FCEFyN (E); consultas de alumnos de FRC en foros (B, antiguas) | G |
| NUCLEO-F429ZI | STM32, Cortex-M4F, 180 MHz | 2 MB / 256 KB | Ethernet | STM32 aparece en RIA y en Robótica Móvil (no necesariamente esta placa) | B; RAM total: G |
| ESP32 DevKit | dos núcleos (versión clásica), hasta 240 MHz | flash externa / 520 KB | Wi-Fi y Bluetooth | RIA; proyecto final FRC | G |
| Raspberry Pi Pico | RP2040, 2 × M0+, 133 MHz | 2 MB externa / 264 KB | no (Pico W: Wi-Fi) | no relevada | G |
| Arduino Uno R3 | ATmega328P, 16 MHz | 32 KB / 2 KB | no | RIA; bibliografía de Informática II | G |

No se relevaron precios ni disponibilidad.

**Frente a las comparables:** la K64F ofrece Ethernet, microSD, sensor y depurador en una sola placa. Su desventaja local es que no se encontró material de cátedra ni comunidad cercana. NXP la listaba como activa [B]; el listado avisa que la producción más nueva ya no trae el FXOS8700CQ. La placa 1 sí responde con el acelerómetro. **Mbed OS:** Arm anunció su fin de vida para julio de 2026 [B]; no usarlo en material nuevo.

## 4. Trabajos finales y proyectos

Conteo por la API pública de **RIA** (repositorio de la UTN, todas las regionales) y **RDU** (UNC). Se cuenta un registro si el término aparece en **título, resumen, descripción o palabras clave**; se revisaron hasta 400 resultados por consulta, sin llegar al tope.

| Término | RIA total | RIA desde 2022 | RDU total | RDU desde 2022 |
|---|---|---|---|---|
| Arduino | 69 | 31 | 8 | 1 |
| ESP32 | 40 | 38 | 0 | 0 |
| Raspberry Pi | 36 | 20 | 2 | 1 |
| STM32 | 17 | 14 | 0 | 0 |
| FreeRTOS | 5 | 4 | 0 | 0 |
| EDU-CIAA / CIAA | 2 | 0 | 1 | 1 |
| LPC17xx / LPC43xx | 2 | 1 | 0 | 0 |
| Kinetis / FRDM / K64F | 0 | 0 | 0 | 0 |

**Cómo leerlo:** subestima (no mira el texto completo), mezcla tipos de documento y carreras, no separa la FRC y no mide cuántos trabajos hay sin depositar. Las búsquedas en bruto devolvían miles de falsos positivos y se descartaron. SEDICI (UNLP) rechazó las consultas automáticas. Para CIAA y LPC se buscaron solo los términos `CIAA`, `LPC1769` y `LPC4337`; para Kinetis, `Kinetis` y `FRDM`.

Fuera de esos repositorios apareció un trabajo de curso en GitHub con FRDM-K64F y uC/OS-III escrito en español; no se identificó el país ni la universidad [B].

## 5. Bolsas de trabajo

Muestra de **6 avisos argentinos** leídos en Jooble y LinkedIn (publicados entre unos días y dos meses antes). Se excluyó un séptimo porque el puesto era en España.

| Tecnología nombrada | Avisos (de 6) |
|---|---|
| ARM Cortex | 3 |
| FreeRTOS | 3 |
| Ethernet o TCP/IP | 3 |
| STM32 | 2 |
| ESP32 | 2 |
| Arduino | 2 |
| Linux embebido, Raspberry Pi, MQTT, FPGA | 1 cada uno |
| NXP / Kinetis / LPC / i.MX, PIC, Zephyr, CAN, Modbus | 0 |

**La muestra es demasiado chica para sacar porcentajes del mercado.** No se pudo leer Computrabajo y no se revisaron la bolsa de trabajo de la FRC ni otras bolsas universitarias. Un cero no significa que no haya demanda: una búsqueda aparte mostró, por ejemplo, un aviso de Santa Fe que pide CAN y RS-485 [B].

## 6. Aplicaciones recomendadas, por prioridad

| # | Aplicación | Cátedras | Competencias | Antes hace falta |
|---|---|---|---|---|
| 1 | Guía de periféricos por registros y con SDK, terminando en FreeRTOS | Informática II, TD II, Tiempo Real | ARM Cortex-M, UART, I²C, RTOS | cadena de herramientas y grabación probadas |
| 2 | Nodo de adquisición Ethernet con Modbus TCP y MQTT, con panel en la PC | TD III, Proyecto Final | TCP/IP, protocolos industriales | probar Ethernet; switch |
| 3 | Monitor de vibraciones: muestreo, FFT, microSD y red | TD III, Proyecto Final | DSP, DMA, sistema de archivos | probar microSD; validar el ancho de banda del sensor |
| 4 | Nodo de control para robot móvil | Robótica Móvil | PID, enlace con ROS | giróscopo, encoders, potencia |

La aplicación 2 puede enlazarse con `galileo-plc`, que ya expone Modbus TCP: la K64F actuaría como cliente o nodo de supervisión. Es una idea sin probar; probar primero solo lectura y sin cargas conectadas.

## Pendiente

- Confirmar con las cátedras qué placas usan hoy y si les interesa probar estas.
- Probar grabación, depuración, Ethernet y microSD antes de ofrecer prácticas.
- Revisar la bolsa de trabajo de la FRC, ampliar la muestra de avisos y repetirla en otra fecha.
- Leer las cátedras de control y medidas, y los planes marcados [B].

## Fuentes

**FRC:** [departamento de Electrónica](https://dptoelectronica.frc.utn.edu.ar/electronica/materias-2/) · [Informática II, planificación 2026](http://www.profesores.frc.utn.edu.ar/electronica/informaticaii/pub/file/Planificacion_InformaticaII_2026.pdf) · [TD I](https://dptoelectronica.frc.utn.edu.ar/electronica/materia/16-tecnicas-digitales-i/) · [TD II](https://dptoelectronica.frc.utn.edu.ar/electronica/wp-content/uploads/2026/03/22_Planificacion-Tecnicas-Digitales-II-2024_rev7.pdf) · [TD III](https://dptoelectronica.frc.utn.edu.ar/electronica/wp-content/uploads/2026/03/29_Tecnicas-Digitales-III-V6.pdf) · [TD IV](https://dptoelectronica.frc.utn.edu.ar/electronica/materia/56-tecnicas-digitales-iv/) · [Software en Tiempo Real](https://dptoelectronica.frc.utn.edu.ar/electronica/materia/52-software-en-tiempo-real/) · [Robótica Móvil](https://dptoelectronica.frc.utn.edu.ar/electronica/wp-content/uploads/2026/03/47_e_FundamentosDeRoboticaMovil_11_CG_V_7.pdf) · [Bioelectrónica](https://dptoelectronica.frc.utn.edu.ar/electronica/wp-content/uploads/2026/03/43_e_bioelectronica_11_CG_V_7.pdf) · [Proyectos finales](https://dptoelectronica.frc.utn.edu.ar/electronica/proyectos-finales/) · [foro UTNianos](https://www.utnianos.com.ar/foro/foro-electr%C3%B3nica?page=2)

**Otras carreras:** [UNT](https://microprocesadores.unt.edu.ar/procesadores/syllabus/) · [UNC, ejemplo con LPC1769](https://github.com/francoriba/robotic_arm_lpc1769) · [UNCuyo MEC414](https://ingenieria.uncuyo.edu.ar/upload/microcontroladores-y-electronica-da-potencia.pdf) · [UNSL](https://www.fica.unsl.edu.ar/wp-content/uploads/2022/12/IM-OCD_14-10-22-TO.pdf) · [UNER, bibliografía de mecatrónica](https://www.fcal.uner.edu.ar/wp-content/uploads/2026/04/Resolucion_CD_No_344_26_Actualizacion_Bibliografia_Sistemas_Mecatronicos_II.pdf) · [UNER, sistemas embebidos](https://posgrado.ingenieria.uner.edu.ar/sistemas-embebidos/) · [UNSJ](https://feriaeducativa.unsj.edu.ar/bioingenieria/) · [UBA](https://cms.fi.uba.ar/uploads/Plan_de_estudios_Bioingenieria_1a33eedbd4.pdf) · [UBA, preguntas frecuentes](https://cms.fi.uba.ar/uploads/Bioingenieria_Preguntas_Frecuentes2026_bb9c095f37.pdf) · [ITBA](https://www.itba.edu.ar/wp-content/uploads/2025/11/plan-estudio-bioingenieria-2025-1.pdf) · [UNC](https://boletin.unc.edu.ar/bitstreams/b602c73a-a62f-4eb6-a947-3a7babb4452c/download) · [Favaloro](https://www.favaloro.edu.ar/files/Plan%20de%20Estudio-%20INGENIERIA%20BIOMEDICA.pdf) · [UNAHUR](https://boletinoficial.unahur.edu.ar/wp-content/uploads/2026/05/RCS.-082-13-05-2026-Expte.-321-2026-Ingenieria-biomedica-rectifica-RCS-N%C2%B0-61-2026.pdf) · [UNL, tecnicatura](https://www.unl.edu.ar/carreras/tecnicatura-universitaria-en-automatizacion-y-robotica/)

**Placas y plataformas:** [NXP FRDM-K64F](https://www.nxp.com/design/design-center/development-boards-and-designs/FRDM-K64F) · [LPC4337](https://nxp.com/products/LPC4337FET256) · [NUCLEO-F429ZI en Zephyr](https://docs.zephyrproject.org/latest/boards/st/nucleo_f429zi/doc/index.html) · [Arm, fin de Mbed](https://www.arm.com/products/iot/mbed-os) · [micro-ROS](https://micro.ros.org/docs/overview/hardware)

**Proyectos:** [RIA](https://ria.utn.edu.ar) · [RDU](https://rdu.unc.edu.ar) · [CESE, trabajo con EDU-CIAA](https://cdn.hackaday.io/files/1813247757766016/LSE-FIUBA-Trabajo-Final-CESE-Santiago-Germino-2018.pdf) · [UNLP, trabajo con EDU-CIAA](http://sedici.unlp.edu.ar/bitstream/handle/10915/63152/Documento_completo.pdf-PDFA.pdf?sequence=1&isAllowed=y) · [curso con FRDM-K64F](https://github.com/cutignolai/Control-de-acceso-TP4)

**Empleo:** [Jooble](https://ar.jooble.org/trabajo-microcontroladores) · [LinkedIn](https://ar.linkedin.com/jobs/firmware-empleos) · [aviso de Santa Fe](https://www.halaxia.com/empleos/ingeniero-electronico-desarrollo-de-firmware-y-sistemas-embebidos-en-santa-fe/27146). Los avisos pueden vencer.
