# Práctica: filtro de Kalman con la FRDM-K64F

**Objetivo:** ver cómo `Q` y `R` cambian el ruido y el retraso, y qué supone el filtro sobre los datos.

**Alcance:** filtra una señal por vez en la PC. **No es fusión sensorial** (la placa no tiene giróscopo) y no mide precisión (no hay ángulo de referencia ni calibración).

## Material

- Para repetir el análisis: PC con Python 3 y NumPy, y la [captura incluida](capturas/imu_crudo_placa1_reposo_2026-11-29.csv). No hace falta la placa.
- Para capturar datos propios: la placa con el firmware [`imu_crudo`](../firmware/imu_crudo/README.md). **Grabarlo reemplaza el programa cargado:** antes, tener copia de la flash y leer [cómo restaurar](../respaldos/RESTAURAR.md).

```bash
python3 scripts/kalman_imu.py documentacion/capturas/imu_crudo_placa1_reposo_2026-11-29.csv
```

Agregar un segundo nombre de archivo exporta la respuesta al escalón para graficarla. Los comandos se ejecutan desde la raíz del repositorio.

## Modelo

El ángulo se supone constante salvo cambios aleatorios (caminata aleatoria):

```latex
x_k = x_{k-1} + w_k,\quad z_k = x_k + v_k,\quad w_k\sim(0,Q),\quad v_k\sim(0,R)
```

En cada muestra:

```latex
P^- = P + Q,\quad K = \frac{P^-}{P^- + R},\quad x = x + K\,(z - x),\quad P = (1-K)\,P^-
```

Con `Q` y `R` fijas, `K` tiende a un valor constante y el filtro equivale a un promedio exponencial. Con ruido blanco y la señal quieta, el desvío se reduce en un factor √((2−K)/K).

*Roll* y *pitch* se calculan con el acelerómetro:

```latex
\text{roll}=\operatorname{atan2}(a_y,a_z),\quad \text{pitch}=\operatorname{atan2}\!\left(-a_x,\sqrt{a_y^2+a_z^2}\right)
```

`R` se estima con la varianza de los primeros 10 s; se evalúa desde los 12 s.

## Resultados de referencia

Captura del 29/11/2026, placa 1, unos 30 s. No se controló que la placa estuviera quieta; las medias de *roll* y *pitch* en tramos de 5 s variaron menos de 0,01°.

### El ruido

| Señal | Autocorrelación entre muestras consecutivas |
| --- | --- |
| *roll*, *pitch* | −0,02: casi sin correlación |
| ejes del magnetómetro | 0,28 a 0,32 |

Una captura anterior del rumbo calculado por el programa de fábrica tenía 0,77 en un tramo estable.

### Reducción del ruido (desde 12 s)

| `Q/R` | K | *roll* | *pitch* | magnetómetro | teoría (ruido blanco) |
| --- | --- | --- | --- | --- | --- |
| 0,1 | 0,270 | 2,5× | 2,5× | 2,0 a 2,1× | 2,5× |
| 0,01 | 0,095 | 4,3× | 4,2× | 2,9 a 3,4× | 4,5× |
| 0,001 | 0,031 | 7,7× | 7,2× | 4,2 a 5,0× | 8,0× |
| 0,0001 | 0,010 | 14,5× | 12,3× | 6,1 a 7,5× | 14,1× |

Sin filtrar, el desvío de *roll* es 0,065° y el de *pitch*, 0,050°.

### Retraso con un escalón sintético

Se suman 10° al *roll* medido a partir de los 20 s. **La placa no hizo ese movimiento.** `t90` es el tiempo hasta seguir el 90 % del salto.

| Filtro | Desvío 12–20 s | `t90` |
| --- | --- | --- |
| `Q/R` = 0,1 | 0,027° | 71 ms |
| `Q/R` = 0,01 | 0,015° | 234 ms |
| `Q/R` = 0,001 | 0,009° | 732 ms |
| `Q/R` = 0,0001 | 0,004° | 2328 ms |
| `Q/R` = 0,001 con puerta | 0,009° | 10 ms |
| `Q/R` = 0,0001 con puerta | 0,004° | 10 ms |

**Puerta (detector de cambios):** si dos innovaciones seguidas superan 4 desvíos con el mismo signo, se suma a `P` el cuadrado de la innovación y el filtro sigue los datos nuevos. No cambió la salida sobre los datos reales sin escalón.

**Límites:** el salto instantáneo favorece a la puerta; con un giro gradual podría no activarse. El umbral se probó solo con esta captura y no con vibraciones, golpes ni giros reales.

## Actividades

1. Ejecutar el script y graficar el escalón. Explicar el compromiso entre ruido y retraso.
2. Comparar la reducción medida con la teórica. ¿Por qué el magnetómetro se aparta más?
3. La innovación normalizada, (z − x)/√(P⁻ + R), debería tener varianza cercana a 1 si el modelo es coherente. Interpretar la columna `var(innov. norm.)` al cambiar `Q`.
4. Cambiar el escalón por una rampa de distintas pendientes. ¿Cuándo deja de actuar la puerta?
5. **Con la placa:** capturar giros entre posiciones conocidas y repetir. Anotar cómo se midió la referencia.
6. **Avanzado:** pasar el filtro al micro en `float` y medir cuánto tarda cada actualización.

Las actividades 4 a 6 no se ensayaron.

## Qué queda para otra práctica

- Calcular el rumbo requiere calibrar antes el magnetómetro. En esta captura la magnitud del campo fue de unos 150 µT, demasiado alta para tomarla como campo terrestre; no se determinó la causa.
- Para fusionar con predicción hace falta un giróscopo u otra fuente de movimiento: ver [odometría y fusión](odometria_y_fusion.md).
