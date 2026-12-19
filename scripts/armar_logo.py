import struct
import sys
from io import BytesIO
from PIL import Image

original, dibujo, salida = sys.argv[1:4]
INICIO = 4096  # aquí empieza la primera imagen, boot_logo.bmp

particion = bytearray(open(original, "rb").read())

# Leer la cabecera del BMP que ya trae el teléfono
tam, _, datos = struct.unpack_from("<III", particion, INICIO + 2)
ancho, alto, _, bits = struct.unpack_from("<iiHH", particion, INICIO + 18)
if particion[INICIO:INICIO + 2] != b"BM" or (bits, datos) != (8, 1078) or ancho % 4:
    sys.exit("El formato del logo no es el esperado")

# Tapar el logo de fábrica, dejando el "powered by android" de abajo
lienzo = Image.open(BytesIO(particion[INICIO:INICIO + tam])).convert("RGB")
lienzo.paste("black", (0, 0, ancho, 780))

# Poner el dibujo (PNG con transparencia) sin suavizar los píxeles
gato = Image.open(dibujo).convert("RGBA").resize((440, 440), Image.NEAREST)
lienzo.paste(gato, ((ancho - 440) // 2, 200), gato)

# Un BMP de 8 bits guarda una paleta de 256 colores y las filas al revés
final = lienzo.quantize(256, dither=Image.Dither.NONE)
rgb = final.getpalette()[:768]
rgb += [0] * (768 - len(rgb))
paleta = b"".join(bytes((rgb[i + 2], rgb[i + 1], rgb[i], 0)) for i in range(0, 768, 3))
pixeles = final.transpose(Image.FLIP_TOP_BOTTOM).tobytes()

# Reemplazar solo la paleta y los píxeles: cabecera y tamaño no cambian
particion[INICIO + 54:INICIO + datos] = paleta
particion[INICIO + datos:INICIO + datos + ancho * alto] = pixeles
open(salida, "wb").write(particion)
