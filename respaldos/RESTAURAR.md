# Restaurar el programa de fábrica (placa 1)

**Estado (30/11/2026): restauración probada dos veces en la placa 1 por la unidad `MBED`, con la copia completa. Después de reconectar el USB, la flash leída fue idéntica a la copia y el menú de fábrica respondió.** El recorte de 80 KiB, la recuperación de un chip protegido y pyOCD no se probaron.

La copia `flash_placa1.bin` es local: no está en git. Se tomó de la placa 1; no usarla en otra placa sin comparar antes su flash. Todos los comandos se ejecutan desde la raíz del repositorio.

## Comprobado

| Control | Resultado |
| --- | --- |
| Tamaño y suma | 1.048.576 bytes; coincide con `SHA256SUMS` |
| Configuración en `0x400`–`0x40F` | `FF`×12 `FE FF FF FF` (sin seguridad) |
| Contenido | el último byte distinto de `FF` está en `0x13FFF`: los primeros 80 KiB |
| Placa, antes de grabar otro firmware | lectura por SWD idéntica a la copia |
| Unidad `MBED` | 1.048.576 bytes libres: igual al tamaño de la copia, sin margen |

## Antes de grabar cualquier firmware

1. Guardar otra copia de `flash_placa1.bin` fuera de esta PC. **Sin ese archivo no hay restauración exacta.**
2. Comprobar la copia:

```bash
(cd respaldos && sha256sum -c SHA256SUMS)
```

3. Confirmar que la placa conectada tiene el contenido de la copia (ver "Verificar").

## Reglas

- Conectar **solo** el USB del OpenSDA y una sola placa.
- Conectar **sin pulsar el botón de reinicio**. Si aparece una unidad `BOOTLOADER` en lugar de `MBED`, **no copiar nada**: es el modo que cambia el firmware del OpenSDA. Desconectar y volver a conectar sin pulsar.
- No desconectar mientras se graba.

## Restaurar por la unidad MBED (probado dos veces)

Comprobar primero la ruta de la unidad; en la PC usada fue `/media/$USER/MBED`.

```bash
cp respaldos/flash_placa1.bin /media/$USER/MBED/ && sync
```

Esperar a que la unidad vuelva a aparecer (en la prueba, menos de 10 s). **Después desconectar y reconectar el USB antes de verificar.** Que `cp` termine sin errores no demuestra que la flash haya quedado bien.

**Observado:** antes de reconectar, la lectura por SWD difirió en 28 bytes, dentro de dos bloques de 16 bytes (`0x0000` y `0x0410`) que conservaban el firmware anterior, y el puerto serie no entregó datos. Tras reconectar, la lectura fue idéntica sin volver a grabar. **Causa probable, no comprobada:** datos viejos en la caché de flash del micro.

Si la copia falla por falta de espacio, se puede usar un recorte de 80 KiB. **El recorte no se probó.** Supone que la interfaz borra la flash antes de grabar; al grabar `imu_crudo` el programa anterior se borró y el resto quedó en `FF`. La verificación completa debe confirmarlo.

```bash
head -c 81920 respaldos/flash_placa1.bin > respaldos/flash_placa1_80k.bin
```

## Verificar

Solo lectura. El script no sobrescribe archivos: usar un nombre nuevo cada vez.

```bash
python3 scripts/k64f_swd_ro.py --dump respaldos/verificacion.bin
```

```bash
cmp respaldos/verificacion.bin respaldos/flash_placa1.bin && echo "IDENTICA"
```

La restauración es correcta **solo si imprime `IDENTICA`**. Como control funcional, pedir el menú de fábrica a 230400 baudios con `python3 scripts/serie.py '\r'` (sin enviar nada no apareció). La salida del script de lectura incluye el identificador único del chip: no publicarla.

## Si algo falla

| Síntoma | Qué hacer |
| --- | --- |
| La unidad `MBED` se desconecta o hay errores USB | cambiar cable o puerto (ya se observó con un cable) y repetir la copia |
| `cmp` encuentra diferencias | primero desconectar y reconectar el USB y volver a verificar. Si sigue, no usar la placa como restaurada; repetir la copia una vez |
| El script informa `Flash PROTEGIDA` | detenerse. No desconectar y reintentar a ciegas |

**Riesgo:** una flash borrada tiene `0xFF` en `0x40C`, y ese valor significa **protegida** tras un reinicio. Una grabación cortada después del borrado podría dejar el chip así. Según el manual, con ese valor el borrado masivo sigue habilitado, que es la vía de recuperación (borra todo y después hay que volver a grabar). **No se probó**, y el script de lectura no borra nada: hacerlo es una decisión aparte.

## Alternativa: pyOCD (sin probar)

pyOCD 0.46.1 está instalado, pero no accede a la sonda sin una regla USB (udev) que no se aplicó. Con acceso, el comando previsto sería:

```bash
pyocd load -t k64f -O auto_unlock=false --base-address 0 respaldos/flash_placa1.bin
```

Mantener `auto_unlock=false`: por defecto pyOCD puede borrar todo un Kinetis protegido.
