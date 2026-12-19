---
theme: light
colors:
  bg: "#ffffff"
  title: "#0048b6"
  sub: "#3a6fd1"
  body: "#1a1a1a"
  bullet: "#0048b6"
  accent: "#0048b6"
  num: "#7a8aa8"
  table-hdr: "#dbe6fa"
  table-row: "#ffffff"
  table-alt: "#eef3fc"
  table-bdr: "#c5d4ef"
  code-bg: "#f2f5fb"
  code-txt: "#1a1a1a"
  code-kw: "#0048b6"
  code-com: "#6b7a90"
  code-str: "#1f7a3a"
  code-sym: "#b3261e"
font: Liberation Sans
scale: 1.7
autosplit: false
---
# Extraer y flashear una ROM
## ZTE Blade A3 Lite · modo download (BROM)

Christopher Alexander Villamarín Pila

*Instituto de Especialidades Técnicas*

19 de diciembre de 2026

---
# El proyecto
## Extracción y flasheo de la ROM de un celular

- **Misión:** reparar y restablecer un celular en desuso, guardando antes una copia de seguridad de su sistema
- **Visión:** alargar la vida de los equipos con herramientas libres y procesos que otros puedan repetir

> "Primero respaldar, después escribir."

---
# Estado inicial
## El teléfono antes de la práctica

- ZTE Blade A3 Lite, modelo P932F20
- Procesador Unisoc SC9832E
- Android 9, parche de octubre de 2019
- Bootloader bloqueado
- Antes de empezar se copiaron las fotos

---
# El problema
## Botón de encendido sin respuesta

- Sin continuidad al presionarlo
- No había repuesto del flex
- El modo download necesita ese botón
- La ROM de internet era de otra región

---
# Desarme y limpieza
## Acceso a la placa principal

- Se retiraron los tornillos, la tapa intermedia, las cámaras y los conectores
- La placa se limpió con limpiaplacas en spray y un cepillo suave

---
# Reparación
## Cables en lugar de botones

- Se soldaron a los contactos del botón
- Se usó flux, pasta de soldar y cautín
- Después fallaron los de volumen
- Se añadieron otros dos cables

---
# Prueba de los cables
## Unir dos cables equivale a presionar

- **Negro + blanco:** encendido
- **Blanco + verde:** bajar volumen
- **Rojo + blanco:** subir volumen
- **Negro + blanco + verde:** modo download

> "El control de volumen aparece en pantalla."

---
# Modo download
## El chip responde antes que Android

- Teléfono apagado
- Unir negro, blanco y verde
- Conectar el cable USB
- Pantalla negra y linterna encendida

> "BROM → FDL1 → FDL2 → computadora"

---
# Programas necesarios
## Dependencia: algo que otro programa necesita

| Programa | Para qué sirve |
| :--- | :--- |
| Python | Ejecuta los programas `.py` del proyecto |
| Pillow | Ayuda a Python a trabajar con imágenes |
| Git | Descarga código desde GitHub |
| GCC y make | Convierten el código en un programa |
| libusb | Permite hablar con el teléfono por USB |
| libxml2 | Lee la lista de particiones |
| `spd_dump` | Lee y escribe la memoria del teléfono |

---
# Instalar y compilar
## Compilar: convertir código en un programa

```bash
sudo apt install libusb-1.0-0-dev
git clone https://github.com/TomKing062/spreadtrum_flash.git
cd spreadtrum_flash
make
```

| Orden | Qué hace |
| :--- | :--- |
| `sudo apt install` | Instala, como una tienda de aplicaciones |
| `git clone` | Descarga el código de `spd_dump` |
| `cd` | Entra en la carpeta |
| `make` | Crea el programa listo para usar |

---
# Descargar la ROM
## Solo para obtener los FDL

- Descargada de Firmware Panda
- Es la versión de Colombia
- Integridad revisada con SHA-256
- No se instaló en el teléfono

---
# Obtener FDL1 y FDL2
## Están dentro del .pac de la ROM descargada

```bash
unzip ROM.zip -d rom_colombia
python3 extraer_fdl.py ROM.pac fdl
grep -A5 '<ID>FDL' fdl/sp9832e_1h10.xml
```

| Archivo | Para qué sirve |
| :--- | :--- |
| `fdl1-sign.bin` | Prepara la RAM · va en `0x5000` |
| `fdl2-sign.bin` | Lee y escribe · va en `0x9EFFFE00` |
| `sp9832e_1h10.xml` | Indica esas direcciones |

---
# Comando de conexión
## Abrir la consola FDL2

```bash
sudo ./spd_dump --wait 900 \
  fdl fdl1-sign.bin 0x5000 \
  fdl fdl2-sign.bin 0x9EFFFE00 exec
```

| Parte | Significado |
| :--- | :--- |
| `sudo` | Permiso para usar el USB |
| `--wait 900` | Espera la conexión hasta 900 segundos |
| fdl archivo dirección | Envía un programa a la memoria RAM |
| `exec` | Ejecuta FDL2 |

---
# Respuesta del teléfono
## Lo que muestra la terminal

- `CHECK_BAUD`: responde el BROM
- `EXEC FDL1`: prepara la RAM
- `EXEC FDL2`: abre la memoria
- `Read Part Done`: partición leída
- `target` = `read`: copia completa

---
# Extraer la ROM original
## 37 particiones en unos 32 minutos, solo lectura

| Comando | Qué hace |
| :--- | :--- |
| `path .` | Guarda los archivos en la carpeta actual |
| `blk_size 0x3000` | Transfiere en bloques de 12 288 bytes |
| `read_parts lista.xml` | Lee las particiones de la lista |
| `reset` | Reinicia el teléfono |

---
# Armar el logo
## La partición guarda varias imágenes BMP

```bash
python3 armar_logo.py rom_original/logo gato.png logo_gato.img
```

| Parte | Tamaño | Qué se hizo |
| :--- | :--- | :--- |
| Índice de imágenes | 4096 bytes | Sin cambios |
| Cabecera BMP | 54 bytes | Sin cambios |
| Paleta de 256 colores | 1024 bytes | Reemplazada |
| Píxeles (480 × 960) | 460 800 bytes | Reemplazados |
| Las otras imágenes | El resto | Sin cambios |

---
# Cambiar el logo
## La partición logo es independiente

- `w logo` escribe la imagen nueva
- `r logo` la vuelve a leer
- Los dos archivos son idénticos
- Antes se probó con `w fbootlogo`

---
# Flashear la ROM original
## w partición archivo

| Partición | Contenido | Tamaño | Velocidad |
| :--- | :--- | :---: | :---: |
| `product` | Módulos del producto | 10 MiB | 13,12 MB/s |
| `vendor` | Controladores | 150 MiB | 13,63 MB/s |
| `boot` | Núcleo de Android | 35 MiB | 11,02 MB/s |
| `recovery` | Modo de recuperación | 35 MiB | 10,33 MB/s |
| `system` | Sistema Android | 1790 MiB | 19,25 MB/s |

---
# Borrado de fábrica
## Un mensaje para el recovery

- `w misc misc_reset.img`
- Es la orden de borrar los datos
- `reset` reinicia el teléfono
- El recovery lee la orden y borra
- No se toca el IMEI ni el bootloader

---
# Primer arranque
## Android vuelve a empezar de cero

- Arranca con el logo del gato
- Muestra la pantalla de bienvenida
- Pide la configuración inicial

---
# Resultado
## Android limpio y funcionando

- Sistema original reescrito
- Solo quedan las apps de fábrica
- Sin cuentas ni datos anteriores
- El logo nuevo se conserva

---
# Conclusiones
## Y recomendaciones

- [x] Botones reemplazados por cables soldados
- [x] ROM original extraída y guardada
- [x] Sistema reescrito y datos borrados
- [x] Logo de arranque personalizado
- [ ] Conseguir el flex de repuesto
- [ ] Guardar otra copia de la ROM en un segundo disco

> "Entender cada comando antes de ejecutarlo."

Código e informe: **github.com/xeland314/zte-blade-a3-lite-rom**
