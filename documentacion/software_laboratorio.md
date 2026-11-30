# Software mínimo para las PC del laboratorio

28/11/2026. Actualizado en el repositorio el 30/11/2026 con las pruebas de grabación; la versión en línea no se actualizó.

**Recomendación: usar Ubuntu y probar primero una PC piloto; usar Windows 10 solo si tiene actualizaciones de seguridad vigentes.** Para empezar alcanza con el SDK de NXP en VS Code, LinkServer y una terminal serie. Esta cadena todavía **no se probó** con nuestras placas.

## Qué sistema usar

Las páginas de cada herramienta no listan las mismas versiones (consulta del 28/11/2026):

| Sistema | [MCUXpresso para VS Code](https://www.nxp.com/design/design-center/software/development-software/mcuxpresso-software-and-tools-/mcuxpresso-for-visual-studio-code:MCUXPRESSO-VSC) | [LinkServer 26.09](https://mcuxpresso.nxp.com/linkserver/latest/) | [Zephyr, versión en desarrollo](https://docs.zephyrproject.org/latest/develop/getting_started/index.html) |
| --- | --- | --- | --- |
| Ubuntu 22.04 | listado | listado | no listado (pide 24.04 o posterior) |
| Ubuntu 24.04 | listado | **no listado** | listado |
| Ubuntu 26.04 | no listado | listado | entra en «24.04 o posterior» |
| Windows 10 | listado | listado | listado |

- **Para el entorno NXP:** Ubuntu **22.04 LTS** figura en ambas herramientas y es el sistema donde revisamos la placa. Su soporte estándar termina en 2027 (dato general, a confirmar).
- **Para sumar Zephyr:** probar Ubuntu 24.04 con LinkServer en la PC piloto. Que no figure no prueba que falle, pero no hay que darlo por compatible. Otra opción es separar entornos.
- **Windows 10:** su soporte normal [terminó el 14/10/2025](https://learn.microsoft.com/en-us/windows/whats-new/extended-security-updates). Debe tener versión 22H2 e inscripción **vigente** en las actualizaciones extendidas (ESU). Para organizaciones comerciales y educativas son hasta tres años, con renovación anual; la página da un precio de lista para organizaciones y hay que consultar a quien administra las licencias. Las ediciones LTSC tienen otro calendario, que no revisamos.

## Requisitos de cada puesto

En las páginas consultadas de MCUXpresso, LinkServer y Zephyr no se indican RAM ni disco mínimos. Estos valores son **nuestra propuesta, sin ensayar**:

| Recurso | Mínimo (perfiles 0 y 1) | Recomendado (con Zephyr y extras) |
| --- | --- | --- |
| Procesador | x86 de 64 bits, 2 núcleos | 4 núcleos |
| RAM | 8 GB | 16 GB |
| Disco libre | 20 GB | 50 GB, en SSD |
| USB | 1 puerto; 2 si se usa también el USB del K64F | lo mismo |
| Red | acceso para instalar | además, un puerto dedicado o switch del banco |

Además: un cable micro-USB **de datos** probado por cada puerto usado, y una cuenta con permisos de administrador para quien instala. El alumnado no debería necesitarlos para trabajar.

## Software por perfiles

| Perfil | Para qué | Software |
| --- | --- | --- |
| **0. Demostración** | usar el programa de fábrica | terminal serie a **230400 baudios** (PuTTY en Windows; `picocom` en Ubuntu) y navegador |
| **1. Prácticas (mínimo recomendado)** | compilar, grabar y depurar | lo anterior, Git, VS Code (1.75.1 o posterior), [MCUXpresso para VS Code](https://www.nxp.com/design/design-center/software/development-software/mcuxpresso-software-and-tools-/mcuxpresso-for-visual-studio-code:MCUXPRESSO-VSC), SDK de FRDM-K64F (2.13 o posterior; incluye o permite sumar FreeRTOS y lwIP), sus herramientas de compilación y [LinkServer](https://mcuxpresso.nxp.com/linkserver/latest/) |
| **2. Zephyr (opcional)** | RTOS y proyectos de red | Python 3.12, CMake 3.28.0 o posterior, compilador de *devicetree* 1.4.6 o posterior, Ninja, `west` y el Zephyr SDK ([guía](https://docs.zephyrproject.org/latest/develop/getting_started/index.html)) |
| **3. Diagnóstico y extras** | según la práctica | Wireshark (Ethernet), PulseView (analizador lógico compatible), [pyOCD](https://pyocd.io/docs/installing) (Python 3.9 o posterior), un broker MQTT; ROS 2 solo para robótica |

La inclusión de FreeRTOS y lwIP en el SDK es conocimiento general: confirmarlo al descargar la versión que se fije. LinkServer dice admitir sondas CMSIS-DAP y OpenSDA; **no probamos que funcione con la interfaz mbed 0201 de nuestra placa**.

### Opción bare-metal

**Sí, es posible**, en Ubuntu y en Windows 10: C y ensamblador con acceso directo a registros, sin SDK de periféricos ni RTOS. Es una alternativa liviana al perfil 1 para aprender registros, interrupciones y arranque, por ejemplo en Informática II. **Probada en la placa 1** (30/11/2026) con [`imu_crudo`](../firmware/imu_crudo/README.md), compilado en Linux y grabado por la unidad `MBED`. No se probó en Windows 10 ni con depuración paso a paso.

| Componente | Qué se usa |
| --- | --- |
| Compilador | Arm GNU Toolchain (`arm-none-eabi-gcc`, `objcopy`, `size`) |
| Construcción | `make` (en Windows hay que instalarlo aparte); CMake es opcional |
| Editor | cualquiera, incluido VS Code |
| Archivos del chip | cabeceras CMSIS del Cortex-M4 y del MK64F12 |
| Archivos de arranque | tabla de vectores, código de inicio y *linker script* |
| Grabar y depurar | LinkServer, o pyOCD con `arm-none-eabi-gdb` |
| Consola | terminal serie |

Las cabeceras, el arranque y el *linker script* pueden tomarse de los archivos del dispositivo del SDK, revisando su licencia, sin usar sus controladores.

**Grabación por la unidad `MBED`:** como opción sin depuración se puede copiar el `.bin` a la unidad USB. No requiere programa grabador y funcionó con la interfaz 0201 en la placa 1 (desde Linux). Revisar antes el binario.

#### Tres cosas que el código de arranque debe resolver

1. **Configuración de la flash.** El *linker script* debe reservar de `0x400` a `0x40F` y llenarlo con valores revisados. Sin esa reserva, código común puede quedar allí y **proteger el chip**, incluso sin posibilidad de borrarlo desde el depurador. En la copia de nuestra placa 1 esos 16 bytes son `FF`, salvo `0x40C = FE` (sin protección).
2. **Watchdog.** Queda activo después del reset. Hay que desactivarlo o atenderlo desde el inicio. Para cambiarlo: escribir `0xC520` y luego `0xD928` en `WDOG_UNLOCK`, dentro de 20 ciclos de bus, esperar un ciclo y configurar dentro de la ventana de 256 ciclos ([manual de referencia](https://www.nxp.com/webapp/Download?colCode=K64P144M120SF5RM), capítulo del WDOG). Hacerlo paso a paso con el depurador puede exceder esos tiempos.
3. **Reloj de los periféricos.** Antes de acceder a un puerto, UART u otro periférico, activar su reloj en los registros `SIM_SCGC`.

**Antes de cada grabación**, revisar los 16 bytes del binario:

```bash
arm-none-eabi-objcopy -O binary programa.elf programa.bin
```

```bash
python -c "print(open('programa.bin','rb').read()[0x400:0x410].hex(' '))"
```

Para la plantilla sin protección de flash se espera `ff ff ff ff ff ff ff ff ff ff ff ff fe ff ff ff`. Si difiere, **no grabar** hasta explicar cada byte. En Ubuntu puede ser necesario usar `python3`.

#### Aceptación del puesto bare-metal

- [ ] Compila la plantilla sin Internet
- [ ] Los bytes `0x400` a `0x40F` son los esperados
- [ ] La copia de fábrica y su restauración ya se probaron en el piloto
- [ ] Un LED parpadea de forma estable, sin reinicios
- [ ] Una interrupción de temporizador funciona
- [ ] El depurador detiene el programa y lee un registro

Conviene que el laboratorio prepare **una sola plantilla probada** y que cada grupo parta de ella. Como base está `imu_crudo`, compilado con el compilador Arm 10-2020-q4; no es una plantilla de curso y no cubre toda esta lista de aceptación (por ejemplo, no usa interrupciones ni se depuró).

## Instalación en cada sistema

| Tema | Ubuntu | Windows 10 |
| --- | --- | --- |
| Puerto serie | agregar la cuenta al grupo `dialout` y volver a iniciar sesión | ver el puerto COM en el Administrador de dispositivos; con la interfaz 0201, **controlador sin probar** |
| Depurador | reglas `udev` para usar la sonda sin `sudo` | instalar LinkServer como administrador y comprobar que detecte la sonda |
| Scripts del proyecto | `serie.py` y `k64f_swd_ro.py` usan funciones de Linux | **no son compatibles**; para el menú, usar PuTTY |
| Zephyr | guía para 24.04 o posterior | funciona desde PowerShell o `cmd` según su guía; probarlo con Python 3.12 |

En la PC donde revisamos la placa, una regla de J-Link daba acceso a `/dev/hidraw`, pero **pyOCD no veía la sonda** por falta de permiso USB. Esta regla es una propuesta que **no probamos**:

```bash
echo 'SUBSYSTEM=="usb", ATTR{idVendor}=="0d28", ATTR{idProduct}=="0204", MODE="0660", GROUP="plugdev", TAG+="uaccess"' | sudo tee /etc/udev/rules.d/50-cmsis-dap.rules && sudo udevadm control --reload-rules && sudo udevadm trigger --subsystem-match=usb
```

Si se usa, la cuenta también debe tener acceso por la sesión o el grupo `plugdev`.

## Mantener las PC iguales

- Fijar y anotar las versiones de sistema, extensión, SDK, LinkServer y compiladores después de aprobar la PC piloto. No actualizar durante el cuatrimestre sin volver a probar.
- Guardar los instaladores y el SDK aprobados, si sus licencias lo permiten. Algunas descargas pueden pedir una cuenta: la gestiona el laboratorio, sin compartirla en los puestos.
- Preparar los proyectos de ejemplo y las dependencias antes de clase, y comprobar que compilen **sin Internet**.
- Descargar solo desde las páginas oficiales.

## Precauciones con las placas

- Respaldar la flash antes del primer cambio. En la placa 1 la [restauración](../respaldos/RESTAURAR.md) por la unidad `MBED` se verificó dos veces; hay que **reconectar el USB antes de verificar**.
- Revisar los bytes `0x400` a `0x40F` de cada binario: una configuración errónea puede proteger el chip.
- Con pyOCD usar `-O auto_unlock=false`, para evitar el borrado automático de un chip protegido.
- No actualizar el OpenSDA como parte de la instalación sin el procedimiento y la imagen oficiales.

## Prueba de aceptación de una PC

Primero en la PC piloto, con la placa 1; después en cada puesto.

- [ ] El sistema recibe actualizaciones de seguridad
- [ ] Aparecen la sonda, el puerto serie y la unidad `MBED`
- [ ] El menú de fábrica responde a 230400 baudios
- [ ] LinkServer detecta la sonda
- [ ] Compila un ejemplo de LED del SDK, sin Internet
- [ ] La flash está respaldada antes de grabar
- [ ] Graba el ejemplo y lo ejecuta
- [ ] Detiene en un punto de interrupción, avanza paso a paso y lee una variable
- [ ] Un ejemplo con FreeRTOS imprime por la consola
- [ ] Se restaura la copia de fábrica y vuelve el menú (obligatoria en el piloto)
- [ ] Según el perfil: ejemplo de Zephyr, captura en Wireshark o con analizador lógico

**Criterio:** un puesto queda aprobado si completa las pruebas de su perfil con una cuenta de alumno. Se anota el resultado junto con las versiones.

## Estado y pendientes

En la PC de las pruebas (Ubuntu 22.04.5, 8 hilos, 15 GiB de RAM visibles) usamos Python 3.10.12, pyOCD 0.46.1 (instalado, sin acceso a la sonda) y el compilador Arm 10-2020-q4 para desensamblar y compilar `imu_crudo`. **No se instalaron ni probaron MCUXpresso, LinkServer ni Zephyr, y no se probó Windows 10.**

1. Elegir el sistema piloto y confirmar licencias de Windows, si se usa.
2. Probar LinkServer con la interfaz 0201, incluida la grabación y la depuración.
3. Fijar las versiones y medir el espacio y la memoria que se usan.

## Fuentes

Consultadas el 28/11/2026:

- [Microsoft: actualizaciones extendidas de Windows 10](https://learn.microsoft.com/en-us/windows/whats-new/extended-security-updates)
- [NXP: MCUXpresso para VS Code](https://www.nxp.com/design/design-center/software/development-software/mcuxpresso-software-and-tools-/mcuxpresso-for-visual-studio-code:MCUXPRESSO-VSC)
- [NXP: documentación de LinkServer](https://mcuxpresso.nxp.com/linkserver/latest/)
- [Zephyr: guía de inicio](https://docs.zephyrproject.org/latest/develop/getting_started/index.html) (rama en desarrollo; los requisitos cambian entre versiones)
- [pyOCD: instalación](https://pyocd.io/docs/installing)

Lo no atribuido a estas páginas es propuesta propia, conocimiento general o resultado de nuestras pruebas.
