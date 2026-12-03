"""Un cuadro completo de la cámara tal como llega: en color, sin ningún proceso.

Es el cuadro 1800 de BROWNIANO 2 (el primero del tramo de los videos del análisis de imagen),
leído del TIFF original, con una barra de escala.

Salida: presentación/recursos/campo_crudo.jpg
Uso (desde «pinzas ópticas/»):  python presentación/armado/campo_crudo.py
"""
import os

from PIL import Image, ImageDraw

import clips as c
import pasos

SALIDA = os.path.join(pasos.AQUI, "..", "recursos", "campo_crudo.jpg")
BARRA_UM = 20


def main():
    tif = pasos.Tiffs(os.path.join(c.VISTAS, "..", "GRABACIONES", pasos.GRABACION))
    im = Image.fromarray(tif.cuadro(pasos.PRIMERO)).convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    largo = BARRA_UM / c.UM_POR_PX
    y, f = im.height - 46, c.fuente(30)
    d.rectangle([28, y - 52, 52 + largo, y + 16], fill=(0, 0, 0, 120))
    d.line([(40, y), (40 + largo, y)], fill=(*c.CREMA, 245), width=4)
    d.text((40, y - 42), f"{BARRA_UM} µm", font=f, fill=(*c.CREMA, 240))
    im.save(SALIDA, quality=92)
    print("escrito", os.path.normpath(SALIDA), im.size)


if __name__ == "__main__":
    main()
