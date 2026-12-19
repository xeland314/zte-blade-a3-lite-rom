"""Prepara una copia de misc que ordena al recovery borrar los datos."""
import sys

original, salida = sys.argv[1:3]
misc = bytearray(open(original, "rb").read())

mensaje = bytearray(2048)
mensaje[0:13] = b"boot-recovery"
orden = b"recovery\n--wipe_data\n"
mensaje[0x40:0x40 + len(orden)] = orden

misc[:2048] = mensaje
open(salida, "wb").write(misc)
