# Hojas de datos y documentos de referencia

**Los PDF no están en este repositorio:** cada nombre de la tabla enlaza al documento en NXP. Los derechos pertenecen a sus titulares (NXP/Freescale). En `SHA256SUMS` están las sumas de las copias consultadas el 28/11/2026; si NXP publica otra versión, no coincidirán. El manual de referencia puede pedir una cuenta de NXP, y las descargas automáticas pueden fallar: usar el navegador. De cada uno se revisó la portada; solo la errata se leyó entera.

| Archivo | Documento | Págs. | Uso |
|---|---|---|---|
| [K64P144M120SF5.pdf](https://www.nxp.com/docs/en/data-sheet/K64P144M120SF5.pdf) | Datasheet Kinetis K64F, Rev. 7, 11/2016 (incluye MK64FN1M0VLL12) | 85 | características y límites del chip |
| [K64P144M120SF5RM.pdf](https://www.nxp.com/webapp/Download?colCode=K64P144M120SF5RM) | Manual de referencia K64, Rev. 5, 01/2021 | 1842 | registros y periféricos. **Leer primero el anexo**: sus cambios no están aplicados en las páginas de la Rev. 4 |
| [FRDMK64F_ERRATA.pdf](https://www.nxp.com/docs/en/errata/FRDMK64F_ERRATA.pdf) | Errata de la placa, Rev. 2.0, 06/2014 | 7 | problemas de hardware de revisiones anteriores |
| [AN4255.pdf](https://www.nxp.com/docs/en/application-note/AN4255.pdf) | FFT para medición eléctrica, Rev. 4 | 43 | base de FFT para el proyecto de vibraciones |
| [AN4745.pdf](https://www.nxp.com/docs/en/application-note/AN4745.pdf) | Optimización de rendimiento en Kinetis K, Rev. 1 | 11 | avanzado |
| [AN5083.pdf](https://www.nxp.com/docs/en/application-note/AN5083.pdf) | DMA para conteo de pulsos, Rev. 0 | 6 | avanzado |
| [AN4373.pdf](https://www.nxp.com/docs/en/application-note/AN4373.pdf) | Mediciones con ADC SAR, Rev. 1 | 14 | prácticas analógicas |
| [AN4503.pdf](https://www.nxp.com/docs/en/application-note/AN4503.pdf) | Gestión de energía en Kinetis, Rev. 2 | 69 | modos de bajo consumo |
| [AN4835.pdf](https://www.nxp.com/docs/en/application-note/AN4835.pdf) | Buenas prácticas de grabación de flash en producción, Rev. 1 | 11 | antes de trabajar con la protección de flash |
| [AN4282.pdf](https://www.nxp.com/docs/en/application-note/AN4282.pdf) | EEPROM con FlexMemory, Rev. 1 | 18 | **no corresponde**: el MK64FN1M0 no tiene FlexMemory |
| [AN4649.pdf](https://www.nxp.com/docs/en/application-note/AN4649.pdf) | Alimentación del sistema Tower, Rev. 0.1 | 13 | **no corresponde** a la FRDM |
| [FSL_MQX_4_1_FRDM-K64F_RN.pdf](https://www.nxp.com/docs/en/release-note/FSL_MQX_4_1_FRDM-K64F_RN.pdf) | Notas de MQX 4.1, Rev. 1, 03/2014 | 12 | histórico |

**Errata y placas Rev D / E3:** el cruce de SDA/SCL (J2 y J4) figura corregido desde el esquemático D1. Para `PTA0` en J2 y el enlace Ethernet entre dos placas, la errata deja la corrección para versiones futuras y no dice cuál.

**No consultados todavía:** [esquemático Rev E3](https://www.nxp.com/webapp/Download?colCode=FRDM-K64F-SCH-E3) y [guía de usuario de la placa](https://www.nxp.com/webapp/Download?colCode=FRDMK64FUG), enlazados desde la [página de la FRDM-K64F](https://www.nxp.com/design/design-center/development-boards-and-designs/FRDM-K64F). Pueden pedir una cuenta de NXP.
