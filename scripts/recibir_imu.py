#!/usr/bin/env python3
"""Recibe las tramas del firmware imu_crudo y las guarda en un CSV.
Solo lee el puerto serie; no envia nada a la placa.
Uso: recibir_imu.py salida.csv [segundos]"""
import glob
import os
import select
import sys
import termios
import time
import tty


def validar(linea):
    """Devuelve los campos de una trama con suma correcta, o None."""
    cuerpo, sep, suma = linea.strip().rpartition(b'*')
    if not sep or len(suma) != 2:
        return None
    x = 0
    for c in cuerpo:
        x ^= c
    if suma.upper() != b'%02X' % x:
        return None
    return cuerpo.decode('ascii', 'replace').split(',')


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    segundos = float(sys.argv[2]) if len(sys.argv) > 2 else 30
    puertos = glob.glob('/dev/serial/by-id/*MBED*') or glob.glob('/dev/serial/by-id/*mbed*')
    if len(puertos) != 1:
        sys.exit('No encuentro un unico puerto serie del OpenSDA')
    fd = os.open(puertos[0], os.O_RDONLY | os.O_NOCTTY | os.O_NONBLOCK)
    tty.setraw(fd)
    a = termios.tcgetattr(fd)
    a[4] = a[5] = termios.B230400
    a[2] |= termios.CLOCAL
    termios.tcsetattr(fd, termios.TCSANOW, a)
    termios.tcflush(fd, termios.TCIFLUSH)

    reloj = 20971520  # nominal; el firmware lo informa en una trama '#'
    resto, buenas, malas, saltos = b'', 0, 0, 0
    anterior = None  # (secuencia, ciclos)
    t = 0.0
    fin = time.monotonic() + segundos
    # 'x': no pisa una captura existente
    with open(sys.argv[1], 'x', encoding='ascii') as f:
        f.write('t_micro_s,t_pc_s,seq,perdidas_sensor,'
                'ax_g,ay_g,az_g,mx_ut,my_ut,mz_ut\n')
        inicio = time.monotonic()
        while time.monotonic() < fin:
            if not select.select([fd], [], [], 0.1)[0]:
                continue
            *lineas, resto = (resto + os.read(fd, 4096)).split(b'\n')
            for linea in lineas:
                c = validar(linea)
                if c is None:
                    malas += 1
                    continue
                if c[0] == '#':
                    print(' '.join(c[1:]))
                    if len(c) == 5 and c[3] == 'reloj_hz':
                        reloj = int(c[4])
                    continue
                if c[0] != 'I' or len(c) != 10:
                    malas += 1
                    continue
                seq, ciclos, perdidas, *v = map(int, c[1:])
                if anterior is not None:
                    if seq != anterior[0] + 1:
                        saltos += 1
                    # contador de 32 bits: da la vuelta cada ~204 s
                    t += ((ciclos - anterior[1]) % 2**32) / reloj
                anterior = (seq, ciclos)
                valores = [x / 4096 for x in v[:3]] + [x / 10 for x in v[3:]]
                f.write(f'{t:.6f},{time.monotonic() - inicio:.4f},{seq},{perdidas},'
                        + ','.join(f'{x:.5f}' for x in valores) + '\n')
                buenas += 1
    os.close(fd)
    print(f'{buenas} muestras, {malas} lineas descartadas, {saltos} saltos de secuencia')
    if buenas > 1 and t > 0:
        print(f'Frecuencia segun el reloj nominal del micro: {(buenas - 1) / t:.1f} Hz')


if __name__ == '__main__':
    main()
