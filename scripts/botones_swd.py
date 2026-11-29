#!/usr/bin/env python3
"""Prueba de SW2 y SW3 por SWD, guiada con Enter (sin tiempos).

Lee las entradas de PORTA y PORTC mientras se mantiene cada boton. Solo lee la
memoria del MCU; no reinicia, no detiene el nucleo ni graba. Necesita que el
programa cargado haya habilitado los relojes de los puertos (la demo de
fabrica lo hace).

Uso: python3 botones_swd.py
"""
import struct
import sys
import time

sys.dont_write_bytecode = True
import k64f_swd_ro as k

PUERTOS = {'PTA': 0x400FF010, 'PTC': 0x400FF090}   # GPIOx_PDIR


def conectar():
    d = k.Dap(k.find_probe())
    d.cmd(0x02, 1)
    d.cmd(0x11, *struct.pack('<I', 1_000_000))
    d.cmd(0x04, 0, 100, 0, 0, 0)
    d.cmd(0x13, 0)
    for bits, seq in ((56, b'\xff' * 7), (16, b'\x9e\xe7'),
                      (56, b'\xff' * 7), (8, b'\x00')):
        d.cmd(0x12, bits, *seq)
    d.dp_read(k.DP_IDCODE)
    d.dp_write(k.DP_ABORT, 0x1E)
    d.dp_write(k.DP_CTRL, 0x50000000)
    for _ in range(100):
        if d.dp_read(k.DP_CTRL) & 0xA0000000 == 0xA0000000:
            break
    else:
        sys.exit('El dominio de depuracion no encendio')
    if d.ap_read(1, 0x00) & 0x04:
        sys.exit('Flash protegida: no se puede leer')
    csw = d.ap_read(0, 0x00)
    d.ahb_write(0x00, (csw & ~0x37) | 0x12)
    return d


def desconectar(d):
    try:
        d.dp_write(k.DP_ABORT, 0x1E)
        d.dp_write(k.DP_SELECT, 0)
        d.dp_write(k.DP_CTRL, 0)
    except IOError:
        pass
    d.cmd(0x03)


def leer(d):
    """Devuelve por puerto (bits siempre en 0, bits siempre en 1) en 0,5 s."""
    ceros = {p: 0xFFFFFFFF for p in PUERTOS}
    unos = dict(ceros)
    fin = time.time() + 0.5
    while time.time() < fin:
        for p, dir_ in PUERTOS.items():
            v = struct.unpack('<I', d.read_mem(dir_, 1))[0]
            unos[p] &= v
            ceros[p] &= ~v & 0xFFFFFFFF
    return {p: (ceros[p], unos[p]) for p in PUERTOS}


def cambiados(suelto_a, apretado, suelto_b):
    """Pines estables en 1 sueltos (antes y despues) y en 0 al apretar."""
    pines = []
    for p in PUERTOS:
        bits = suelto_a[p][1] & suelto_b[p][1] & apretado[p][0]
        pines += [f'{p}{i}' for i in range(32) if bits >> i & 1]
    return pines


def main():
    d = conectar()
    resultado = {}
    try:
        for boton in ('SW2', 'SW3'):
            print(f'\n===== {boton} =====')
            input('1) NO toques ningun boton y presiona Enter... ')
            antes = leer(d)
            input(f'2) MANTEN {boton} apretado y, sin soltarlo, presiona Enter... ')
            apretado = leer(d)
            print('   leido, ya puedes soltarlo')
            input(f'3) Con {boton} suelto, presiona Enter... ')
            despues = leer(d)
            resultado[boton] = cambiados(antes, apretado, despues)
            print('   pines que bajaron al apretar:',
                  ', '.join(resultado[boton]) or 'ninguno')
    finally:
        desconectar(d)
    print('\n===== RESUMEN =====')
    for boton, pines in resultado.items():
        print(f'{boton}: {", ".join(pines) or "ningun cambio detectado"}')


if __name__ == '__main__':
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print('\nPrueba cancelada')
