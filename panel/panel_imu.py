#!/usr/bin/env python3
"""Panel local en vivo para el firmware imu_crudo. Solo biblioteca estandar.
No escribe en la placa. Atiende unicamente en 127.0.0.1.

Uso: panel_imu.py                         datos en vivo del puerto serie
     panel_imu.py --repetir captura.csv   repite una captura (sin placa)
     [--puerto 8765]"""
import argparse
import collections
import csv
import glob
import json
import os
import select
import sys
import termios
import threading
import time
import tty
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'scripts'))
from recibir_imu import validar  # noqa: E402  (misma validacion de tramas)

CAMPOS = ('ax_g', 'ay_g', 'az_g', 'mx_ut', 'my_ut', 'mz_ut')


class Datos:
    """Ultimas muestras, numeradas, para que cada navegador siga las suyas."""

    def __init__(self, origen):
        self.lock = threading.Lock()
        self.cola = collections.deque(maxlen=3000)  # unos 30 s
        self.n = 0
        self.estado = {'origen': origen, 'descartadas': 0, 'saltos': 0,
                       'perdidas': 0, 'aviso': '', 'tramo': 0}

    def agregar(self, t, valores):
        with self.lock:
            self.n += 1
            self.cola.append((self.n, [round(t, 4), *valores, self.estado['tramo']]))

    def cambiar(self, **kw):
        with self.lock:
            self.estado.update(kw)

    def sumar(self, clave):
        with self.lock:
            self.estado[clave] += 1

    def desde(self, n):
        with self.lock:
            nuevas = [m for i, m in self.cola if i > n]
            return self.n, nuevas, dict(self.estado)


def repetir(datos, ruta):
    with open(ruta, newline='') as f:
        filas = [(float(r['t_micro_s']), [float(r[c]) for c in CAMPOS])
                 for r in csv.DictReader(f)]
    if len(filas) < 2:
        raise SystemExit('Captura sin datos')
    while True:
        inicio = time.monotonic()
        for t, v in filas:
            espera = inicio + (t - filas[0][0]) - time.monotonic()
            if espera > 0:
                time.sleep(espera)
            datos.agregar(t, v)
        datos.sumar('tramo')  # al volver a empezar, la pagina reinicia los filtros


def leer_puerto(datos):
    puertos = glob.glob('/dev/serial/by-id/*MBED*') or glob.glob('/dev/serial/by-id/*mbed*')
    if len(puertos) != 1:
        raise OSError('No encuentro un unico puerto serie del OpenSDA')
    fd = os.open(puertos[0], os.O_RDONLY | os.O_NOCTTY | os.O_NONBLOCK)
    try:
        tty.setraw(fd)
        a = termios.tcgetattr(fd)
        a[4] = a[5] = termios.B230400
        a[2] |= termios.CLOCAL
        termios.tcsetattr(fd, termios.TCSANOW, a)
        termios.tcflush(fd, termios.TCIFLUSH)
        reloj, resto, anterior, t = 20971520, b'', None, 0.0
        ultima = time.monotonic()
        datos.sumar('tramo')
        while True:
            if time.monotonic() - ultima > 3:
                datos.cambiar(aviso='Sin tramas validas. ¿La placa tiene cargado imu_crudo?')
            if not select.select([fd], [], [], 0.2)[0]:
                continue
            bloque = os.read(fd, 4096)
            if not bloque:
                raise OSError('se corto el puerto serie')
            *lineas, resto = (resto + bloque).split(b'\n')
            resto = resto[-256:]
            for linea in lineas:
                c = validar(linea)
                try:
                    if c and c[0] == '#':
                        if c[3] == 'reloj_hz':
                            reloj = int(c[4])
                        elif c[3].startswith(('error', 'reinicio')):
                            datos.cambiar(aviso=f'La placa informa: {c[3]} {c[4]}')
                        continue
                    if not c or c[0] != 'I' or len(c) != 10:
                        raise ValueError
                    seq, ciclos, perdidas, *v = map(int, c[1:])
                except (ValueError, IndexError):
                    datos.sumar('descartadas')
                    continue
                if anterior:
                    if seq <= anterior[0]:      # el micro se reinicio
                        datos.sumar('tramo')
                    else:
                        if seq != anterior[0] + 1:
                            datos.sumar('saltos')
                        t += ((ciclos - anterior[1]) % 2**32) / reloj
                anterior = (seq, ciclos)
                ultima = time.monotonic()
                datos.cambiar(perdidas=perdidas, aviso='')
                datos.agregar(t, [x / 4096 for x in v[:3]] + [x / 10 for x in v[3:]])
    finally:
        os.close(fd)


def en_vivo(datos):
    while True:
        try:
            leer_puerto(datos)
        except (OSError, termios.error) as e:
            datos.cambiar(aviso=f'Puerto serie: {e}. Reintentando.')
            time.sleep(1)


def servidor(datos, puerto):
    class Manejador(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            # rechaza nombres ajenos (evita que otra pagina lea los datos)
            if self.headers.get('Host', '').split(':')[0] not in ('localhost', '127.0.0.1'):
                return self.send_error(403)
            if self.path == '/':
                with open(os.path.join(AQUI, 'panel_imu.html'), 'rb') as f:
                    cuerpo = f.read()
                self.send_response(200)
                self.send_header('Content-Type', 'text/html; charset=utf-8')
                self.send_header('Content-Length', str(len(cuerpo)))
                self.send_header('Cache-Control', 'no-store')
                self.end_headers()
                self.wfile.write(cuerpo)
            elif self.path == '/datos':
                self.send_response(200)
                self.send_header('Content-Type', 'text/event-stream')
                self.send_header('Cache-Control', 'no-store')
                self.end_headers()
                n = datos.desde(0)[0]
                try:
                    while True:
                        n, muestras, estado = datos.desde(n)
                        estado['m'] = muestras
                        self.wfile.write(f'data: {json.dumps(estado)}\n\n'.encode())
                        self.wfile.flush()
                        time.sleep(0.1)
                except (BrokenPipeError, ConnectionResetError):
                    pass
            else:
                self.send_error(404)

    s = ThreadingHTTPServer(('127.0.0.1', puerto), Manejador)
    s.daemon_threads = True
    return s


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--repetir', metavar='CSV')
    ap.add_argument('--puerto', type=int, default=8765)
    args = ap.parse_args()
    if args.repetir:
        datos = Datos('repeticion')
        hilo = threading.Thread(target=repetir, args=(datos, args.repetir), daemon=True)
    else:
        datos = Datos('vivo')
        hilo = threading.Thread(target=en_vivo, args=(datos,), daemon=True)
    s = servidor(datos, args.puerto)
    hilo.start()
    print(f'Panel en http://localhost:{args.puerto}  (Ctrl+C para salir)', flush=True)
    try:
        s.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
