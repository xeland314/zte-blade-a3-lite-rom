import struct
import sys
from pathlib import Path

CABECERA, ENTRADA = 2124, 2580  # tamaños fijos del formato .pac


def texto(datos):
    """Los nombres vienen en UTF-16 y rellenos con ceros."""
    return datos.decode("utf-16le", "replace").split("\0")[0]


pac, salida = Path(sys.argv[1]), Path(sys.argv[2])
salida.mkdir(exist_ok=True)

with pac.open("rb") as f:
    # En el byte 1076: cuántos archivos hay y dónde empieza el índice
    cantidad, indice = struct.unpack_from("<II", f.read(CABECERA), 1076)
    f.seek(indice)
    entradas = [f.read(ENTRADA) for _ in range(cantidad)]

    for e in entradas:
        if struct.unpack_from("<I", e)[0] != ENTRADA:
            sys.exit("Este .pac usa otra versión del formato")
        ident, nombre = texto(e[4:516]), texto(e[516:1028])
        tam_alto, pos_alto, tam, _, _, pos = struct.unpack_from("<6I", e, 1532)
        tam |= tam_alto << 32
        pos |= pos_alto << 32
        print(f"{ident:20} {tam:>12}  {nombre}")

        if ident in ("FDL", "FDL2") or nombre.endswith(".xml"):
            f.seek(pos)
            destino = salida / Path(nombre.replace("\\", "/")).name
            destino.write_bytes(f.read(tam))
            print("   guardado en", destino)
