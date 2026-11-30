# Fuentes externas

Fecha: 28/11/2026; las filas de otras fechas lo indican.

| Documento | Dirección | Observación |
|---|---|---|
| Página del producto K64 | https://www.nxp.com/products/K64_120 | listado oficial de documentación |
| Datasheet K64F | https://www.nxp.com/docs/en/data-sheet/K64P144M120SF5.pdf | `curl` recibió 404; se guardó desde el navegador |
| Manual de referencia | https://www.nxp.com/webapp/Download?colCode=K64P144M120SF5RM | la página indica acceso restringido; descargado a mano |
| AN4255, AN4282, AN4373, AN4503, AN4649, AN4745, AN4835, AN5083 | `https://www.nxp.com/docs/en/application-note/<código>.pdf` | enlaces vistos en la página del producto; descargados a mano |
| Errata de la placa | https://www.nxp.com/docs/en/errata/FRDMK64F_ERRATA.pdf | descargada a mano; enlace visto después en la página de la FRDM-K64F |
| Notas de MQX 4.1 | https://www.nxp.com/docs/en/release-note/FSL_MQX_4_1_FRDM-K64F_RN.pdf | ídem |
| Página de la FRDM-K64F | https://www.nxp.com/design/design-center/development-boards-and-designs/FRDM-K64F | enlaces a esquemáticos y guía de usuario (29/11/2026) |
| Aviso de revisión del manual | https://www.nxp.com/pcn/202101028I | visto en una búsqueda |
| Zephyr, placa `frdm_k64f` | https://docs.zephyrproject.org/latest/boards/nxp/frdm_k64f/doc/index.html | visto en una búsqueda |
| DAPLink | https://daplink.io/ | no se obtuvo la imagen ni el procedimiento para esta placa |
| Hoja de datos FXOS8700CQ, Rev. 8 | https://www.nxp.com/docs/en/data-sheet/FXOS8700CQ.pdf | registros y escalas usados en `imu_crudo` (29/11/2026) |
| Zephyr, `frdm_k64f.dts` | https://github.com/zephyrproject-rtos/zephyr/blob/main/boards/nxp/frdm_k64f/frdm_k64f.dts | dirección I²C del sensor (29/11/2026) |
| Zephyr, pines de `frdm_k64f` | https://github.com/zephyrproject-rtos/zephyr/blob/main/boards/nxp/frdm_k64f/frdm_k64f-pinctrl.dtsi | pines de I2C0 y UART0 (29/11/2026) |

## Herramientas

- pyOCD 0.46.1 (`pipx install pyocd`).
- `arm-none-eabi-objdump` (GNU Arm Embedded 10-2020-q4) para el desensamblado.
- Scripts propios en `scripts/`, solo con la biblioteca estándar de Python 3.
