#!/usr/bin/env python3
"""Rechaza una imagen cuya configuracion de flash o vectores no sean los esperados."""
import struct
import sys

img = open(sys.argv[1], "rb").read()
esperado = bytes([0xFF] * 12 + [0xFE, 0xFF, 0xFF, 0xFF])
if len(img) < 0x410 or img[0x400:0x410] != esperado:
    sys.exit("ERROR: configuracion de flash incorrecta. NO GRABAR.")
sp, reset = struct.unpack_from("<II", img, 0)
if sp != 0x20030000 or not (reset & 1) or not 0x410 <= reset < len(img):
    sys.exit("ERROR: vector inicial incorrecto. NO GRABAR.")
print(f"Imagen verificada: {len(img)} bytes, SP=0x{sp:08x}, reset=0x{reset:08x}, "
      f"0x400-0x40F={img[0x400:0x410].hex()}")
