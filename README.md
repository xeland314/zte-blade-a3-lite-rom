# ROM del ZTE Blade A3 Lite desde Linux

Extraer la ROM original de un ZTE Blade A3 Lite (P932F20, Unisoc SC9832E), flashearla y cambiar el logo de arranque, sin desbloquear el bootloader.

<img src="imagenes/arranque.jpg" alt="ZTE Blade A3 Lite arrancando con un gato pixelado como logo" width="240">

El proceso completo está explicado en [el artículo del blog](https://xeland314.github.io/es/blogs/flashear-rom-zte-blade-a3-lite/).

> [!WARNING]
> Esto se probó en un solo teléfono, con Android 9 y la compilación `GEN_BO_D_A3_Lite_V1.0`. Escribir en la partición equivocada puede dejarlo inservible, y el último paso borra todos los datos. Úsalo solo en un equipo tuyo y con respaldo.

## Contenido

| Ruta | Qué es |
| :--- | :--- |
| `scripts/extraer_fdl.py` | Saca FDL1, FDL2 y el XML con sus direcciones de un `.pac` |
| `scripts/armar_logo.py` | Pone un PNG como logo de arranque en una copia de la partición `logo` |
| `scripts/armar_misc.py` | Prepara una copia de `misc` que ordena el borrado de fábrica |
| `lista.xml` | Las 37 particiones que se leen |
| `informe/` | Informe técnico en PDF y Word |
| `presentacion/` | Diapositivas en Markdown para `slides` y en PDF |

## Requisitos

- Linux y Python 3. Para el logo, también Pillow: `pip install pillow`
- [`spd_dump`](https://github.com/TomKing062/spreadtrum_flash), compilado desde su código fuente
- Una ROM `.pac` del mismo modelo, solo para obtener los FDL

## Uso

1. Sacar los FDL y ver sus direcciones:

   ```bash
   python3 scripts/extraer_fdl.py ROM.pac fdl
   grep -A5 '<ID>FDL' fdl/sp9832e_1h10.xml | grep -E 'ID>|Base'
   ```

2. Abrir la consola. Después, con el teléfono apagado, mantener encendido + bajar volumen y conectar el USB:

   ```bash
   mkdir -p rom_original verificacion
   sudo ./spd_dump --wait 900 \
     fdl fdl/fdl1-sign.bin 0x5000 \
     fdl fdl/fdl2-sign.bin 0x9EFFFE00 \
     exec
   ```

3. Extraer la ROM original, en la consola `FDL2 >`:

   ```text
   path rom_original
   blk_size 0x3000
   read_parts lista.xml
   ```

4. Preparar el logo y el borrado, en otra terminal:

   ```bash
   python3 scripts/armar_logo.py rom_original/logo imagenes/gato.png logo_gato.img
   python3 scripts/armar_misc.py rom_original/misc misc_reset.img
   ```

5. Escribir. En la versión probada, `w` **no pide confirmación**:

   ```text
   w logo logo_gato.img
   path verificacion
   r logo
   w product rom_original/product
   w vendor rom_original/vendor
   w boot rom_original/boot
   w recovery rom_original/recovery
   w system rom_original/system
   ```

   Cada escritura debe terminar con `target` y `written` iguales. Antes de seguir, `cmp logo_gato.img verificacion/logo` no debe mostrar diferencias.

6. Borrar los datos y reiniciar. **Este es el punto sin retorno:**

   ```text
   w misc misc_reset.img
   reset
   ```

## Lo que no está aquí

No se incluyen la ROM, los FDL ni las particiones extraídas. El firmware es de ZTE, y la copia de un teléfono contiene su IMEI y su calibración: no la publiques.

## Autor

Christopher Villamarín ([xeland314](https://github.com/xeland314)). Práctica para el Instituto de Especialidades Técnicas, diciembre de 2026.

## Licencia

[MIT](LICENSE). No cubre los logotipos ni las marcas de ZTE, Android y el Instituto de Especialidades Técnicas, que pertenecen a sus dueños.
