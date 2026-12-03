"""La portada y el cierre: el experimento hecho dato, sin render.

Concepto: el líquido se ve en las líneas que dibujan las partículas libres al ser arrastradas, y la
pinza es el único punto que no se mueve. En el cierre el láser ya se apagó: ese punto se soltó y
su camino se va con el resto.

No hay simulación: son las trayectorias medidas de LASER 5 (12/11, 241 s, 63 partículas), giradas
180° para que la trampa quede a la derecha del título.
  inicio   los primeros 150 s, con la partícula atrapada (el punto rojo, en la posición del láser)
  final    la grabación entera; desde los 174 s la partícula ya no está en la trampa y se ve su camino
Estilo: líneas y puntos con un halo suave sobre el papel de las diapositivas, un solo tono (el azul
de las figuras) y el rojo del láser como único acento. Sin textos: lo que es cada cosa lo dicen las notas.

Salida: presentación/recursos/tapas/<nombre>.jpg y <nombre>_fondo.jpg (lavada, para detrás de texto)
Uso (desde «pinzas ópticas/»):  python presentación/armado/tapas.py
"""
import os

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
PINZAS = os.path.abspath(os.path.join(AQUI, "..", ".."))
SALIDA = os.path.join(AQUI, "..", "recursos", "tapas")
GRABACION = "LASER 5"
ANCHO, ALTO, S = 1920, 1080, 2                     # la imagen, y cuánto más grande se dibuja para que las líneas queden suaves
ESCALA, CORTE_Y = 1.5, 230                         # px de la imagen por px del sensor, y desde qué fila se recorta
SENSOR = (1280, 1024)
UM_POR_PX = 0.09461
PAPEL, TINTA, AZUL, ROJO = (233, 230, 224), (28, 34, 43), (29, 94, 148), (216, 58, 43)


def a_imagen(x_px, y_px):
    """Del sensor (girado 180°) a la imagen, ya en la escala de dibujo."""
    return (SENSOR[0] - np.asarray(x_px)) * ESCALA * S, ((SENSOR[1] - np.asarray(y_px)) * ESCALA - CORTE_Y) * S


def datos():
    t = pd.read_csv(os.path.join(PINZAS, "datos", GRABACION, "trayectorias.csv"))
    a = pd.read_csv(os.path.join(PINZAS, "datos", GRABACION, "atrapada.csv"))
    cat = pd.read_csv(os.path.join(PINZAS, "datos", "catalogo.csv")).set_index("grabacion").loc[GRABACION]
    atrapadas = set(a.particula.dropna().astype(int))
    fin_trampa = float(a[a.en_trampa == 1].t_s.max())
    suelta = a[(a.t_s > fin_trampa) & a.x_um.notna()]
    laser = (float(cat.laser_x_px), float(cat.laser_y_px))
    # el camino de la que se soltó, en px del sensor (atrapada.csv lo da en µm desde el láser, con y hacia abajo)
    camino = (laser[0] + suelta.x_um.values / UM_POR_PX, laser[1] + suelta.y_um.values / UM_POR_PX)
    return t[~t.particula.isin(atrapadas) & t.x_px.notna() & (t.colision == 0)], laser, camino


def trazo(d, x, y, color, ancho, alfa0, alfa1):
    """Una trayectoria: más tenue donde empezó, más marcada donde terminó."""
    n = len(x)
    for k in range(1, n):
        if abs(x[k] - x[k - 1]) + abs(y[k] - y[k - 1]) < 60 * S:           # sin unir a través de un hueco del seguimiento
            alfa = int(255 * (alfa0 + (alfa1 - alfa0) * (k / n) ** 1.6))
            d.line([(x[k - 1], y[k - 1]), (x[k], y[k])], fill=(*color, alfa), width=ancho)


def dibujar(nombre, hasta_s, con_trampa):
    tr, laser, camino = datos()
    hasta_s = min(hasta_s, float(tr.t_s.max()))
    lineas = Image.new("RGBA", (ANCHO * S, ALTO * S), (0, 0, 0, 0))
    puntos = Image.new("RGBA", lineas.size, (0, 0, 0, 0))
    rojo = Image.new("RGBA", lineas.size, (0, 0, 0, 0))
    dl, dp, dr = ImageDraw.Draw(lineas), ImageDraw.Draw(puntos), ImageDraw.Draw(rojo)
    for pid, s in tr[tr.t_s <= hasta_s].groupby("particula"):
        if len(s) < 60:
            continue
        x, y = a_imagen(s.x_px.values, s.y_px.values)
        trazo(dl, x, y, AZUL, int(2.0 * S), 0.10, 0.9)
        r = 3.4 * S
        dp.ellipse([x[-1] - r, y[-1] - r, x[-1] + r, y[-1] + r], fill=(*AZUL, 255), outline=(*PAPEL, 255), width=S)
    lx, ly = a_imagen(*laser)
    if con_trampa:
        for r, alfa in ((30, 70), (16, 110)):                                   # dos anillos finos alrededor de la trampa
            dr.ellipse([lx - r * S, ly - r * S, lx + r * S, ly + r * S], outline=(*ROJO, alfa), width=S)
        r = 5 * S
        dr.ellipse([lx - r, ly - r, lx + r, ly + r], fill=(*ROJO, 255))
    else:
        x, y = a_imagen(*camino)
        trazo(dl, x, y, TINTA, int(1.8 * S), 0.35, 0.95)
        r = 4 * S
        dp.ellipse([x[-1] - r, y[-1] - r, x[-1] + r, y[-1] + r], fill=(*TINTA, 255), outline=(*PAPEL, 255), width=S)
        r = 16 * S
        dr.ellipse([lx - r, ly - r, lx + r, ly + r], outline=(*ROJO, 150), width=S)      # donde estaba la trampa
    im = Image.new("RGBA", lineas.size, (*PAPEL, 255))
    halo = lineas.filter(ImageFilter.GaussianBlur(9 * S))
    halo.putalpha(halo.getchannel("A").point(lambda v: int(v * 0.7)))
    for capa in (halo, lineas, rojo.filter(ImageFilter.GaussianBlur(10 * S)), rojo, puntos):
        im.alpha_composite(capa)
    im = im.convert("RGB").resize((ANCHO, ALTO), Image.LANCZOS)
    os.makedirs(SALIDA, exist_ok=True)
    im.save(os.path.join(SALIDA, nombre + ".jpg"), quality=93, subsampling=0)
    # la versión para ir detrás de texto: apenas desenfocada y lavada hacia el papel
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(5)), np.float32)
    lavada = a + (np.array(PAPEL, np.float32) - a) * 0.72
    Image.fromarray(lavada.astype(np.uint8)).save(os.path.join(SALIDA, nombre + "_fondo.jpg"), quality=90)
    print("escrita", nombre)


if __name__ == "__main__":
    dibujar("inicio", 150.0, True)
    dibujar("final", float("inf"), False)
