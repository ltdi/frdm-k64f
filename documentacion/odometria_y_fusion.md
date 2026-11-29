# Odometría y fusión sensorial

La FRDM-K64F **sirve como nodo de odometría y adquisición, pero sola no permite una fusión inercial completa**: no tiene giróscopo. Tampoco trae encoders ni etapa de potencia.

| Recurso | Qué aporta | Límite |
| --- | --- | --- |
| FTM1 y FTM2 | dos decodificadores de cuadratura por hardware ([datasheet](https://www.nxp.com/docs/en/data-sheet/K64P144M120SF5.pdf)) | ver el conflicto de pines |
| FXOS8700CQ | acelerómetro (±2, ±4 u ±8 g) y magnetómetro (±1200 µT); 1,563 a 800 Hz con un sensor y hasta 400 Hz en modo híbrido ([datasheet](https://www.nxp.com/docs/en/data-sheet/FXOS8700CQ.pdf)) | sin giróscopo |
| Cortex-M4F | unidad de punto flotante | simple precisión: usar `float` en los filtros |
| Ethernet, UART | envío de datos a la PC | Ethernet sin probar en nuestras placas |

### Conflicto entre encoders y Ethernet

En el chip de 100 pines, estas son las salidas de los decodificadores:

| Decodificador | Pines (fases A/B) | Otra función en esos pines |
| --- | --- | --- |
| FTM1 | PTA12/PTA13 | recepción de datos Ethernet (RMII) |
| FTM1 | PTB0/PTB1 | gestión del PHY Ethernet (MDIO/MDC) |
| FTM2 | PTB18/PTB19 | no es Ethernet |

**Inferencia:** si la placa usa RMII por esos pines, con Ethernet solo queda un decodificador por hardware, FTM2. Un robot diferencial necesitaría resolver el segundo encoder por interrupciones, un contador externo u otra placa. No está confirmado que FTM1 quede disponible al comunicar por UART: no usar Ethernet en el programa no desconecta el PHY, que podría seguir manejando PTA12 y PTA13. No usar FTM1 sin revisar el esquemático. **Falta confirmar con el esquemático Rev E3** el conexionado y que los pines salgan a los conectores.

## Odometría y qué se puede fusionar

Para un robot diferencial, con avances de rueda dᵣ y dₗ y separación b:

```latex
\Delta s=\frac{d_r+d_l}{2},\quad \Delta\theta=\frac{d_r-d_l}{b},\quad x \mathrel{+}= \Delta s\cos\left(\theta+\tfrac{\Delta\theta}{2}\right),\quad y \mathrel{+}= \Delta s\sin\left(\theta+\tfrac{\Delta\theta}{2}\right)
```

Después se actualiza θ sumando Δθ. Los contadores son de 16 bits: hay que leerlos antes de que el avance supere medio rango y calcular la diferencia con signo. La odometría acumula error por deslizamiento y por errores en el radio de las ruedas y en b.

| Combinación | Sensores adicionales | Qué permite estimar | Límite principal |
| --- | --- | --- | --- |
| Acelerómetro y magnetómetro | ninguno | inclinación y rumbo, con la placa casi quieta | aceleraciones e interferencias magnéticas |
| Encoders | 2 encoders | pose relativa (x, y, θ) | deriva |
| Encoders y magnetómetro | 2 encoders | rumbo corregido | motores y metales perturban el campo |
| Giróscopo y acelerómetro | giróscopo | inclinación dinámica | el rumbo sigue derivando |
| Encoders y giróscopo | ambos | pose con mejor detección de giros | la posición sigue derivando |
| Lo anterior y una referencia externa | cámara con marcas, UWB o GNSS en exterior | corregir la deriva de posición | costo, cobertura e integración |

No conviene obtener la posición integrando dos veces el acelerómetro: los pequeños errores crecen rápidamente.

### Bibliotecas y giróscopo

- **Biblioteca de NXP:** su [hoja técnica](https://www.nxp.com/docs/en/data-sheet/XSFLK_DS.pdf) (creada en 2015) indica soporte para FRDM-K64F, licencia BSD de 3 cláusulas, filtro de Kalman indirecto en la fusión con giróscopo y una configuración de 200 Hz de muestreo y 25 Hz de fusión. Su versión actual y compatibilidad no se comprobaron.
- **Placa FRDM-STBC-AGM01:** agregaba el giróscopo FXAS21002C, pero [NXP la da como discontinuada](https://www.nxp.com/products/no-longer-manufactured/sensor-toolbox-development-boards-for-a-9-axis-solution-using-fxas21002c-and-fxos8700cq:FRDM-STBC-AGM01). [Zephyr documenta el *shield*](https://docs.zephyrproject.org/latest/boards/shields/frdm_stbc_agm01/doc/index.html). No conviene basar un curso en conseguirla.
- **Alternativa propuesta:** un módulo con giróscopo por I²C o SPI, a elegir según disponibilidad y controlador.
- **Zephyr:** la [página de la placa](https://docs.zephyrproject.org/latest/boards/nxp/frdm_k64f/doc/index.html) lista el FXOS8700 y el FTM como PWM y temporizador; **no menciona decodificación de cuadratura**. Hay que prever la posibilidad de escribir o adaptar ese controlador.

## Prácticas propuestas

| Nivel | Práctica | Material adicional | Qué se mide |
| --- | --- | --- | --- |
| Introductorio | A. Adquirir y calibrar acelerómetro y magnetómetro | ninguno | ruido, desplazamiento del cero y rumbo antes y después de calibrar |
| Introductorio | B. Un encoder por FTM | encoder y adaptación de niveles según haga falta | pulsos contados contra vueltas conocidas; desborde |
| Avanzado | C. Odometría diferencial | base móvil, 2 encoders, motores y potencia | error en recta, giro y recorrido cuadrado en ambos sentidos |
| Avanzado | D. Filtro complementario y después Kalman para inclinación | giróscopo | respuesta y deriva contra una referencia angular |
| Profesional | E. EKF de pose y sesgo del giróscopo, y comparación con ROS | base de C y giróscopo | error contra una trayectoria de referencia, con fallas y perturbaciones |

**Primera etapa sin comprar nada:** la práctica A y algoritmos de C y D con datos simulados o grabados. En A hay que alejar la placa de metales e imanes. En nuestras pruebas, la demo de brújula respondió, pero **no verificó el magnetómetro por separado**.

### Reparto de tareas propuesto

En la K64F, FreeRTOS tendría tareas separadas para encoders y control, sensores, estimación y comunicación. Cada muestra debe llevar su marca de tiempo; la comunicación no debe demorar el control. Las frecuencias se fijan después de medir tiempo de cálculo y variación del período.

Para ROS, primero enviaría datos por UART o UDP a un nodo puente en la PC. Después se puede comparar con `robot_localization`, que ofrece filtros EKF y UKF. Según un [resumen de su documentación](https://docs.ros.org/en/rolling/p/robot_localization/preparing_sensor_data.html), hay que respetar unidades, ejes, marcos y covarianzas, y entregar la IMU en ENU. No pudimos leer la documentación completa. micro-ROS en la FRDM-K64F no está verificado.

## Encaje y próximos pasos

Encaja con la [planificación de Fundamentos de Robótica Móvil de la FRC](https://dptoelectronica.frc.utn.edu.ar/electronica/wp-content/uploads/2026/03/47_e_FundamentosDeRoboticaMovil_11_CG_V_7.pdf), que incluye ROS, encoders y odometría, sensores inerciales, filtros complementario y de Kalman, y PID.

1. Confirmar en el esquemático los pines de FTM1 y FTM2, sus niveles y su acceso físico.
2. Probar la carga de un programa propio y registrar datos del FXOS8700.
3. Elegir interfaz de comunicación y solución para el segundo encoder.
4. Recién entonces elegir giróscopo, encoders y base móvil.

Este análisis se hizo con documentación: **no se probó odometría ni fusión sensorial en las placas**, y no se relevaron precios.
