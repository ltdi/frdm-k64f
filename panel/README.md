# Panel en vivo de `imu_crudo`

Muestra en el navegador *roll*, *pitch* y los tres ejes del magnetómetro, sin filtrar y con el [filtro de Kalman](../documentacion/practica_kalman.md). Servidor local en Python, solo con la biblioteca estándar, y una página sin dependencias externas. No escribe en la placa y atiende solo en `127.0.0.1`.

Los comandos se ejecutan desde la raíz del repositorio. Después abrir <http://localhost:8765> en la misma PC.

## Capturas

**En vivo**, placa 1, durante la prueba del 30/11/2026 (tema oscuro):

![Panel en vivo: indicadores y gráficos de roll, pitch y magnetómetro, sin filtrar y con Kalman](capturas/panel_en_vivo_placa1_2026-11-30.jpg)

**Repitiendo** la captura guardada del 29/11/2026, sin placa (tema claro):

![Panel repitiendo una captura, rotulado REPETICIÓN](capturas/panel_repeticion.jpg)

Las dos usan Q/R = 0,001 y el detector de cambios apagado. Los ángulos difieren entre ellas porque son registros distintos; no se controló la posición de la placa. El campo magnético está sin calibrar.

## Sin placa: repetir una captura

```bash
python3 panel/panel_imu.py --repetir documentacion/capturas/imu_crudo_placa1_reposo_2026-11-29.csv
```

El panel lo rotula **REPETICIÓN** y vuelve a empezar al terminar la captura.

## En vivo

Requiere la placa con [`imu_crudo`](../firmware/imu_crudo/README.md) y el USB del OpenSDA (Linux). **Grabar el firmware reemplaza el programa cargado:** ver antes [cómo restaurar](../respaldos/RESTAURAR.md). Después de la prueba del 30/11/2026, la placa 1 volvió al programa de fábrica.

```bash
python3 panel/panel_imu.py
```

No ejecutar a la vez `recibir_imu.py`, `serie.py` ni otro programa que lea el puerto: se reparten los datos. Para otro puerto web: `--puerto 8766`.

## Cómo funciona

| Archivo | Función |
| --- | --- |
| `panel_imu.py` | lee el puerto serie (o el CSV), valida cada trama igual que `scripts/recibir_imu.py`, guarda unos 30 s y los envía a la página cada 100 ms (*server-sent events*, en `/datos`) |
| `panel_imu.html` | calcula *roll* y *pitch*, aplica el Kalman y dibuja los gráficos |

El panel no guarda capturas: para eso está `recibir_imu.py`.

## Controles

| Control | Efecto |
| --- | --- |
| Q/R | cambia el filtro y lo recalcula sobre las muestras guardadas (unos 30 s) |
| Detector de cambios | la "puerta" de la práctica |
| Medir R | recalcula `R` con las 300 muestras siguientes; **dejar la placa quieta**. También se mide sola al empezar |
| Pausar | congela los gráficos; permite recorrerlos con el puntero o, con un gráfico enfocado, con las flechas |

Si la placa se mueve mientras se mide `R`, el filtro queda mal ajustado: repetir la medición.

## Estado de las pruebas (30/11/2026)

- **Con la captura repetida:** gráficos, pausa, lectura con el puntero, medición de `R`, reinicio al repetir, vista angosta (375 px) y consola sin mensajes. En un salto sintético, el filtro de la página dio el mismo `t90` que el script: 732 ms sin puerta y 10 ms con puerta.
- **Lectura serie con un pseudoterminal simulado:** conversión de tramas, descarte de líneas erróneas, salto de secuencia, reinicio del micro y aviso por falta de tramas.
- **Acceso:** escucha en `127.0.0.1`; rechaza otro nombre de `Host` (403) y otras rutas (404).
- **En vivo, placa 1:** unos 20 s observados: 98,4 muestras por segundo, sin saltos de secuencia ni sobrescrituras detectadas, 1 línea descartada. No se controló el movimiento de la placa.
- **Cierre:** la prueba en vivo se dio por terminada sin que se informaran observaciones sobre la respuesta al movimiento. Después se [restauró el programa de fábrica](../respaldos/RESTAURAR.md): flash idéntica y menú funcionando.
- **No probado:** la respuesta a movimientos controlados, el funcionamiento prolongado, Windows y las flechas del teclado.

Los colores son los primeros de una paleta de referencia; no se ejecutó su validador (falta Node en la PC).
