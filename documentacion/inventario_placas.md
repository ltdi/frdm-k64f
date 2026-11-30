# Inventario de placas FRDM-K64F

Modelo informado: FRDM-K64F Rev D, 700-28163, SCH-28163 Rev E3. Según el LTDI, las cuatro se recibieron y nunca se usaron. El UID es el leído del MCU por SWD.

| N.º | Serial USB del OpenSDA | UID del MCU | OpenSDA | Flash protegida | Copia de la flash | Estado |
|---|---|---|---|---|---|---|
| 1 | (registro local) | (registro local) | mbed 0201 | no | sí | revisada en parte (ver README) |
| 2 | — | — | — | — | — | en la universidad, sin verificar |
| 3 | — | — | — | — | — | en la universidad, sin verificar |
| 4 | — | — | — | — | — | en la universidad, sin verificar |

## Placa 1: lista de control al 28/11/2026

Hecho: serial y versión, protección, copia de la flash, menú serie, nivel de burbuja, LED azul, SW2 y SW3 (nivel en el pin) y eco por el USB del K64F.

Agregado el 30/11: grabación de [`imu_crudo`](../firmware/imu_crudo/README.md) y restauración verificada; terminó con el programa de fábrica. Pendiente: Ethernet y microSD.

## Lista de control por placa

- [ ] Serial USB y versión del OpenSDA
- [ ] Protección de la flash
- [ ] Copia de la flash y SHA-256
- [ ] Menú serie a 230400 baudios
- [ ] Nivel de burbuja (dejar plana, inclinar en cuatro direcciones, anotar colores)
- [ ] LED azul (calibración de la brújula)
- [ ] Botones SW2 y SW3
- [ ] Eco serie por el USB del K64F
- [ ] Ethernet
- [ ] microSD
