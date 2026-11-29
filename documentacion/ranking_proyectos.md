# Ranking de proyectos FRDM-K64F

28/11/2026

**Conviene empezar por A1, el registrador en red, en versión mínima; como desafío de rendimiento, B1, el analizador de espectro.** Las ideas las propuso un modelo Claude Opus; la revisión y el orden son de una segunda pasada. El orden es un juicio sobre cumplimiento del objetivo, viabilidad, valor didáctico, costo y seguridad, sin puntaje numérico.

| Puesto | Proyecto | Grupo | Por qué ahí | Persona-semanas (estimación de Opus) |
| --- | --- | --- | --- | --- |
| 1 | A1. Registrador en red | hardware | usa casi toda la placa, poco material, entrega por etapas | 10–12 |
| 2 | B1. Analizador de espectro | procesamiento | económico y medible; exige ADC, DMA, DSP y red | 10–14 |
| 3 | A3. Minilaboratorio en red | hardware | muy didáctico, pero son tres instrumentos y una etapa analógica | 12–15 |
| 4 | B3. Pasarela cifrada | procesamiento | casi sin compras; aporta menos a electrónica | 12–16 |
| 5 | B2. Control de motor sin sensor | procesamiento | el mayor reto de tiempo real; más costo y riesgo | 15–20 (parece optimista) |
| 6 | A2. Pasarela CAN–Ethernet con motor | hardware | como se propuso, no se puede construir | 14–18 |

Los plazos son para equipos de tres. Por grupo: **A1 > A3 > A2** y **B1 > B3 > B2**.

## A. Usar casi todo el hardware

### A1. Registrador ambiental en red

Un nodo mide, guarda en microSD con marca de tiempo y publica por Ethernet.

- **En la placa:** acelerómetro y magnetómetro, ADC, RTC, microSD, Ethernet (HTTP y MQTT), USB, LED RGB, botones, consola serie, y CRC y funciones criptográficas del chip.
- **A comprar:** sensores analógicos (temperatura, luz, divisor de batería).
- **Arquitectura:** FreeRTOS con tareas de adquisición (temporizador, ADC y DMA), registro por bloques con CRC y HMAC, red e interfaz.
- **Riesgo:** microSD y Ethernet sin probar. La placa y la PC no pueden escribir la tarjeta a la vez.
- **Límite:** una clave guardada en un chip sin protección da garantías débiles. El HMAC detecta cambios hechos sin la clave; no es una firma legal. La versión mínima puede dejar la criptografía para el final.

**Aplicaciones aproximadas** (estimadas, sin ensayar)

| Aplicación | ¿Sirve? | Alcance o requisito |
| --- | --- | --- |
| Ambiente de laboratorio o invernadero (temperatura, luz) | sí, con sensores | mediciones lentas, historial y alarmas |
| Golpes, inclinación y manipulación de equipos o envíos | sí | sensor de la placa; para envíos falta alimentación autónoma |
| Vibración de máquinas | limitado | con 800 muestras/s, menos de 400 Hz en teoría; el ancho útil hay que medirlo |
| Baterías de 12 V | sí, con adaptación | acondicionar y calibrar |
| Consumo eléctrico de red | solo con medidor aislado certificado | nunca conectar la red eléctrica a la placa |
| Registro con valor legal o de seguridad crítica | no | no está certificado |

### A3. Minilaboratorio en red

Generador, osciloscopio de 2 canales y analizador lógico de 8 bits controlados desde el navegador.

- **En la placa:** ADC y DAC con disparo por temporización y DMA, comparador como disparo, Ethernet, USB serie, microSD, botones, LED y acelerómetro como canal de demostración (uso algo forzado).
- **A comprar:** entrada analógica con divisor, *buffer* y desplazamiento, y puntas. Las entradas deben tener protección.
- **Riesgo:** diseño analógico. Opus estima menos de unos 100 kHz útiles. No se verificó que las salidas DAC y los pines necesarios sean accesibles.

**Aplicaciones aproximadas** (estimadas, sin ensayar; límites de diseño a validar)

| Aplicación | ¿Sirve? | Alcance o requisito |
| --- | --- | --- |
| Señales de audio (20 Hz a 20 kHz) | sí, con entrada analógica | forma de onda, nivel y frecuencia con 96 a 200 kS/s; no es un analizador de audio de alta fidelidad. La resolución efectiva es menor que 16 bits |
| Generador de audio y señales de prueba | sí, con *buffer* y filtro | DAC de 12 bits |
| Osciloscopio general | limitado | buena forma hasta unos 40 a 80 kHz, según resolución y con unas 10 muestras por ciclo |
| UART | sí | objetivo inicial: hasta 115 200 o 460 800 baudios |
| I²C | sí | objetivo: 100 y 400 kHz |
| SPI | limitado | objetivo: reloj de hasta unos 500 kHz; requiere muestreo digital de al menos 2 MS/s, a demostrar |
| CAN | posible, con transceptor | usar el controlador CAN en modo de solo escucha; ocupa PTB18/PTB19 y excluye FTM2 |
| RS-232 o RS-485 | sí, con adaptador | **nunca directo** a los pines |
| USB o Ethernet de otros equipos | no | requiere un analizador dedicado |
| Encoders (por ejemplo, 5 kHz) | sí, con adaptación de 12 V | desfase de A y B, sentido, frecuencia, ciclo de trabajo y posibles pulsos perdidos |
| Contar posición de encoder | sí, para uno por hardware | FTM2, si PTB18/PTB19 son accesibles |

Con 8 canales a 1 byte por muestra, 2 MS/s y 150 KB de memoria darían unos **75 ms de captura**. La tasa por GPIO y DMA todavía no está demostrada. Toda entrada externa necesita protección.

### A2. Pasarela CAN–Ethernet con motor

Controlaba un motor con encoder, publicaba Modbus TCP y conversaba con nodos CAN.

**Conflicto:** en el chip de 100 pines, CAN solo sale por PTA12/PTA13 o PTB18/PTB19. PTA12/PTA13 son de Ethernet en esta placa, y el decodificador FTM2 necesita PTB18/PTB19. **No pueden usarse a la vez CAN, Ethernet y FTM2.** FTM1 también comparte sus pines con Ethernet.

**Para rescatarlo:** leer el encoder con un contador externo y conservar CAN, o quitar CAN y usar FTM2. Hay que confirmar los demás pines. Requiere transceptor CAN, puente H, motor con encoder y un segundo nodo para probar CAN. Además necesita parada de emergencia y un puente que quede deshabilitado durante el arranque; el botón de la placa no sirve como parada de seguridad.

**Aplicaciones aproximadas** (estimadas, de la versión rediseñada)

| Aplicación | ¿Sirve? | Alcance o requisito |
| --- | --- | --- |
| Banco didáctico de control de un motor de continua con encoder | sí | lazo de velocidad o posición, con potencia y protecciones externas |
| Prácticas de Modbus TCP con una PC o con un PLC | sí, a validar | probar primero con variables simuladas |
| Pasarela de CAN a Ethernet para sensores de banco | sí, si conserva CAN | transceptor y definición de mensajes |
| Observar un bus CAN de un vehículo o una máquina | solo con autorización | solo escucha y con aislación; no transmitir sobre equipos en servicio |
| PLC industrial o función de seguridad | no | no está certificado |

## B. Exigir el procesamiento

Todos los ciclos son **estimaciones**: hay que medirlos con el contador de ciclos del Cortex-M4. La CPU corre a 120 MHz y su unidad de punto flotante es de simple precisión.

### B1. Analizador de espectro de 2 canales

FFT continua de 4096 puntos, con espectrograma enviado a la PC por UDP.

- **Hardware:** 2 ADC, disparo por temporización, DMA y Ethernet. A comprar: entrada analógica o módulo de micrófono.
- **Carga:** unos 260 000 ciclos por trama y canal (FFT, ventana y magnitud). RAM estimada: unos 140 KB de 256 KB, a verificar según el solapamiento y la distribución de memoria.

| Caso con 2 canales | CPU estimada | Lectura |
| --- | --- | --- |
| 75 % de solapamiento, 200 kS/s por canal | 85 % | meta exigente |
| 75 % de solapamiento, 236 kS/s por canal | 100 % | sin margen |
| 50 % de solapamiento, 250 kS/s por canal | 53 % | queda margen |

Con 50 %, la CPU permitiría unos 473 kS/s, pero el ADC de 16 bits llega a **461,467 kS/s** como máximo en las condiciones del datasheet. La red y las demás tareas reducen el margen.

- **Éxito:** máxima frecuencia sostenida 10 minutos sin desbordes de DMA, con carga medida y error menor que un intervalo de frecuencia frente a un tono conocido de una referencia verificada.
- **Riesgo:** entrada analógica, precisión del ADC y competencia por el bus entre ADC y Ethernet.

**Aplicaciones aproximadas** (estimadas, sin ensayar)

| Aplicación | ¿Sirve? | Alcance o requisito |
| --- | --- | --- |
| Audio | **sí, el uso más directo** | a 48 kS/s y 4096 puntos, intervalos de 11,7 Hz; tonos, armónicos y ruido. Micrófono o entrada de línea acondicionada; no es un instrumento calibrado |
| Ultrasonido, como detección de fugas de aire | posible, con sensor adecuado | a 461 kS/s, teoría hasta 230 kHz; el filtro analógico bajará el límite útil. A 250 kS/s, intervalos de 61 Hz |
| Vibración | sí | con el sensor de la placa, menos de 400 Hz en teoría; más ancho requiere un acelerómetro analógico externo |
| Armónicos de red de 50 Hz | sí, con transductor aislado certificado | el armónico 50 está en 2,5 kHz; no es un medidor homologado. Nunca conexión directa |
| Corriente de motores para buscar anomalías | posible | sensor de corriente aislado y casos de referencia; no asegura un diagnóstico |
| RF directa (FM, Wi-Fi, 433 MHz) | **no** | sin etapa de RF, el muestreo no alcanza |
| RF con etapa externa que baje la frecuencia | posible, avanzado | detector en cuadratura con salidas I y Q en los 2 ADC. A 250 kS/s se observaría en teoría una banda de hasta 250 kHz centrada en el oscilador (±125 kHz), menos por los filtros. Por ejemplo, HF para radioafición |
| Potencia de RF | limitado | un detector externo entrega el nivel, no el espectro |

Para I/Q se usaría una FFT compleja, distinta de dos FFT independientes: hay que **recalcular la carga**. También hay que medir el desajuste entre canales.

### B3. Pasarela Ethernet cifrada

Túnel UDP experimental con AES-CTR y HMAC-SHA256, para perfilar cada etapa.

- **Carga:** Opus supone unos 50 ciclos por byte: alrededor de 19 Mb/s como techo con toda la CPU. No alcanzaría los 100 Mb/s del enlace.
- **Éxito propuesto:** 15 Mb/s sostenidos y ningún error de autenticación en un millón de paquetes válidos; también comprobar que rechace paquetes alterados y repetidos. Requiere definir topología y generador de tráfico; `iperf3` solo no basta. La meta deja poco margen y debe confirmarse.
- **Seguridad:** en AES-CTR no se puede repetir el contador con una clave, tampoco tras reiniciar. Un número aleatorio sin control no basta como garantía. Es un ejercicio, no una pasarela lista para producción.

**Aplicaciones aproximadas** (estimadas, sin ensayar)

La placa tiene un solo puerto Ethernet. Una pasarela natural convierte **serie, CAN o sensores locales a Ethernet cifrado**; no se intercala entre dos redes Ethernet como un cortafuegos de dos puertos.

| Aplicación | ¿Sirve? | Alcance o requisito |
| --- | --- | --- |
| Telemetría autenticada y cifrada de sensores | sí | muy por debajo del techo estimado |
| Puerto serie de un equipo de laboratorio a red | sí, con adaptador de niveles | definir claves y reconexión |
| Audio sin comprimir | posible | mono, 48 kS/s y 16 bits son 0,77 Mb/s de datos; faltan medir latencia y pérdidas |
| Video | limitado | solo un flujo ya comprimido por otro equipo y de tasa baja; la placa no lo comprime en este proyecto |
| VPN de oficina o enlace de 100 Mb/s | no | el techo estimado es de unos 19 Mb/s y no es un producto de seguridad auditado |

### B2. Control vectorial de motor sin sensor

Control de corriente, observador y estimación de posición en una interrupción; velocidad y telemetría en FreeRTOS.

- **A comprar:** inversor trifásico, motor y fuente limitada en corriente.
- **Carga:** 3500 a 4000 ciclos por período: **58 a 67 % a 20 kHz** y **88 a 100 % a 30 kHz**.
- **Éxito:** control estable al menos a 20 kHz, variación temporal menor que 1 µs, 10 de 10 arranques y error de velocidad menor que ±2 % en régimen, en condiciones definidas.
- **Riesgo:** arranque sin sensor, pines por verificar y daño del motor o inversor. Necesita protecciones por hardware y ensayo gradual.

**Aplicaciones aproximadas** (estimadas, con un inversor adecuado)

| Aplicación | ¿Sirve? | Alcance o requisito |
| --- | --- | --- |
| Ventiladores y bombas pequeñas de motor sin escobillas | candidatas naturales | baja tensión; ajustar a cada motor |
| Motor de dron en banco | posible | **sin hélice**; la corriente y la velocidad eléctrica pueden exceder el inversor o el lazo |
| Estabilizador (*gimbal*) | no con el control sin sensor solo | a velocidad nula o muy baja necesita un sensor de posición |
| Ruedas de robot con motor sin escobillas | limitado | arranque con carga y baja velocidad suelen requerir sensores |
| Banco para enseñar control vectorial | sí | es el uso más realista, con fuente limitada y protecciones |

A 20 kHz, una frecuencia eléctrica de 1 kHz deja 20 ciclos de control por vuelta eléctrica. Con un motor de 7 pares de polos equivale a unas 8600 rpm. Es una referencia de diseño, no un límite comprobado.

## Antes de empezar y camino recomendado

**Nada de esto se probó en la placa.** De 4 placas se revisó una. Antes de prometer plazos hay que probar la carga y recuperación de un programa propio, Ethernet, microSD y botones, y confirmar en el esquemático los pines que llegan a los conectores.

- [ ] A1, etapa 1: acelerómetro y registro en microSD
- [ ] A1, etapa 2: publicación por Ethernet
- [ ] A1, etapa 3: integridad y cifrado
- [ ] B1, etapa 1: un canal, midiendo ciclos y desbordes
- [ ] B1, etapa 2: segundo canal y espectrograma

Cada etapa debe cerrar con una medición y puede ser una entrega.

## Fuentes y alcance

- Pines de CAN y FTM, velocidad del ADC y recursos del chip: [datasheet K64P144M120SF5, Rev. 7](https://www.nxp.com/docs/en/data-sheet/K64P144M120SF5.pdf) (copia local).
- Pines asignados a Ethernet: [soporte de la placa en Zephyr](https://raw.githubusercontent.com/zephyrproject-rtos/zephyr/main/boards/nxp/frdm_k64f/frdm_k64f-pinctrl.dtsi).

Los esfuerzos, ciclos, uso de memoria y rendimiento de red son estimaciones sin ensayo. No se relevaron precios.
