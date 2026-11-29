#!/usr/bin/env python3
"""Envia (opcionalmente) un texto al puerto serie del OpenSDA y muestra la respuesta.
230400 baudios (demo de fabrica de la FRDM-K64F).
Uso: serie.py [texto] [segundos]"""
import glob, os, select, sys, termios, time, tty
ports = glob.glob('/dev/serial/by-id/*MBED*') or glob.glob('/dev/serial/by-id/*mbed*')
if len(ports) != 1:
    sys.exit('No encuentro un unico puerto serie del OpenSDA')
send = sys.argv[1].encode().decode('unicode_escape').encode() if len(sys.argv) > 1 else b''
secs = float(sys.argv[2]) if len(sys.argv) > 2 else 4
fd = os.open(ports[0], os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
tty.setraw(fd)
a = termios.tcgetattr(fd)
a[4] = a[5] = termios.B230400
a[2] |= termios.CLOCAL
termios.tcsetattr(fd, termios.TCSANOW, a)
def read_for(t):
    out, end = b'', time.time() + t
    while time.time() < end:
        if select.select([fd], [], [], 0.1)[0]:
            out += os.read(fd, 4096)
    return out
before = read_for(1)
if send:
    os.write(fd, send)
data = before + read_for(secs)
os.close(fd)
print(f'{ports[0]}\n{len(data)} bytes recibidos')
print(data.decode('ascii', 'backslashreplace'))
