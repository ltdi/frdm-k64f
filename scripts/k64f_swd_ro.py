#!/usr/bin/env python3
"""Diagnostico y respaldo de SOLO LECTURA de un K64F por CMSIS-DAP v1 (hidraw).

No reinicia ni detiene el nucleo, no escribe memoria del MCU y nunca escribe
en el MDM-AP (donde esta la orden de borrado masivo).

Uso: k64f_swd_ro.py                 -> estado SWD y seguridad
     k64f_swd_ro.py --dump flash.bin -> ademas copia 1 MiB de flash
"""
import argparse, glob, hashlib, os, select, struct, sys

AP, READ = 0x01, 0x02
DP_IDCODE, DP_ABORT, DP_CTRL, DP_SELECT = 0x0, 0x0, 0x4, 0x8


def find_probe():
    found = []
    for path in sorted(glob.glob('/sys/class/hidraw/hidraw*')):
        info = open(path + '/device/uevent').read().upper()
        if '00000D28:00000204' in info:
            found.append('/dev/' + os.path.basename(path))
    if len(found) != 1:
        sys.exit(f'Se esperaba una sonda 0d28:0204 y hay {len(found)}')
    return found[0]


class Dap:
    def __init__(self, dev):
        self.fd = os.open(dev, os.O_RDWR)

    def cmd(self, *data):
        pkt = bytes(data)
        os.write(self.fd, b'\x00' + pkt.ljust(64, b'\x00'))
        if not select.select([self.fd], [], [], 2)[0]:
            raise IOError('la sonda no responde')
        resp = os.read(self.fd, 64)
        if resp[0] != pkt[0]:
            raise IOError(f'respuesta inesperada {resp[:4].hex()}')
        return resp

    def xfer(self, req, value=None):
        data = b'' if value is None else struct.pack('<I', value)
        r = self.cmd(0x05, 0, 1, req, *data)
        if r[1] != 1 or r[2] != 1:
            raise IOError(f'fallo SWD, ack=0x{r[2]:02x}')
        return struct.unpack_from('<I', r, 3)[0] if req & READ else None

    def dp_read(self, a):
        return self.xfer(READ | a)

    def dp_write(self, a, v):
        self.xfer(a, v)

    def ap_read(self, ap, reg):
        self.dp_write(DP_SELECT, ap << 24 | (reg & 0xF0))
        return self.xfer(AP | READ | (reg & 0x0C))

    def ahb_write(self, reg, v):
        """Solo CSW/TAR del AHB-AP (AP 0)."""
        assert reg in (0x00, 0x04)
        self.dp_write(DP_SELECT, 0)
        self.xfer(AP | reg, v)

    def read_mem(self, addr, words):
        out = bytearray()
        while words:
            # bloques que no cruzan el limite de 1 KiB del autoincremento
            chunk = min(words, (0x400 - (addr & 0x3FF)) // 4)
            self.ahb_write(0x04, addr)
            left = chunk
            while left:
                n = min(left, 14)
                r = self.cmd(0x06, 0, n, 0, AP | READ | 0x0C)
                if r[1] != n or r[3] != 1:
                    raise IOError(f'fallo leyendo 0x{addr:08x}, ack=0x{r[3]:02x}')
                out += r[4:4 + 4 * n]
                left -= n
            addr += chunk * 4
            words -= chunk
        return bytes(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dump', metavar='ARCHIVO')
    args = ap.parse_args()

    dev = find_probe()
    d = Dap(dev)
    print('Sonda:', dev)
    d.cmd(0x02, 1)                                    # DAP_Connect SWD
    try:
        d.cmd(0x11, *struct.pack('<I', 1_000_000))    # 1 MHz
        d.cmd(0x04, 0, 100, 0, 0, 0)
        d.cmd(0x13, 0)
        for bits, seq in ((56, b'\xff' * 7), (16, b'\x9e\xe7'),
                          (56, b'\xff' * 7), (8, b'\x00')):
            d.cmd(0x12, bits, *seq)
        print(f'DP IDCODE : 0x{d.dp_read(DP_IDCODE):08x}')
        d.dp_write(DP_ABORT, 0x1E)                    # limpia errores
        d.dp_write(DP_CTRL, 0x50000000)               # energiza depuracion
        for _ in range(100):
            if d.dp_read(DP_CTRL) & 0xA0000000 == 0xA0000000:
                break
        else:
            sys.exit('El dominio de depuracion no encendio')

        idr = d.ap_read(1, 0xFC)
        st = d.ap_read(1, 0x00)
        print(f'MDM-AP IDR: 0x{idr:08x}')
        print(f'MDM-AP estado: 0x{st:08x}')
        if idr != 0x001C0000:
            sys.exit('El AP 1 no es el MDM-AP de Kinetis; me detengo')
        secured = bool(st & 0x04)
        for bit, name in ((0x02, 'flash lista'), (0x04, 'SEGURIDAD activa'),
                          (0x08, 'fuera de reset'), (0x20, 'mass erase permitido'),
                          (0x40, 'backdoor key habilitada')):
            print(f'  {name:24}: {"si" if st & bit else "no"}')
        if secured:
            print('Flash PROTEGIDA: no se intenta leer ni desbloquear.')
            return

        csw = d.ap_read(0, 0x00)
        d.ahb_write(0x00, (csw & ~0x37) | 0x12)       # 32 bits, autoincremento
        word = lambda a: struct.unpack('<I', d.read_mem(a, 1))[0]
        print(f'CPUID     : 0x{word(0xE000ED00):08x}')
        print(f'SIM_SDID  : 0x{word(0x40048024):08x}')
        print('UID       :', '-'.join(f'{word(0x40048054 + 4 * i):08x}' for i in range(4)))
        fsec = d.read_mem(0x400, 16)
        print('Config flash 0x400:', fsec.hex(), f'(FSEC=0x{fsec[12]:02x})')
        sp, pc = struct.unpack('<II', d.read_mem(0, 2))
        print(f'Vector inicial: SP=0x{sp:08x} Reset=0x{pc:08x}')

        if args.dump:
            if os.path.exists(args.dump):
                sys.exit(f'{args.dump} ya existe; no lo sobrescribo')
            image = bytearray()
            for base in range(0, 0x100000, 0x4000):
                image += d.read_mem(base, 0x1000)
                if base % 0x40000 == 0:
                    print(f'  leyendo 0x{base:06x}...', flush=True)
            with open(args.dump, 'xb') as f:
                f.write(image)
            print(f'Guardado {args.dump}: {len(image)} bytes, '
                  f'sha256={hashlib.sha256(image).hexdigest()}')
    finally:
        try:
            d.dp_write(DP_ABORT, 0x1E)
            d.dp_write(DP_SELECT, 0)
            d.dp_write(DP_CTRL, 0)
        except IOError:
            pass
        d.cmd(0x03)                                   # DAP_Disconnect


if __name__ == '__main__':
    main()
