"""Las «ventanas de seguimiento»: el motivo que acompaña toda la presentación.

Cada ventana es un cuadrado de 9 µm de lado, SIEMPRE a la misma escala, con la trayectoria
medida de una partícula (recursos/datos/particula.json), el contorno de la partícula (radio
1.5 µm) en su última posición y, si el láser está prendido, una cruz roja en la trampa.
Libre, la trayectoria llena la ventana; atrapada, es un punto.

Salida: recursos/ventanas/<estado>.png (fondo transparente, 900 px)
Uso (desde «pinzas ópticas/»):  python presentación/armado/ventanas.py
"""
import json
import os

import numpy as np
from PIL import Image, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
RECURSOS = os.path.join(AQUI, "..", "recursos")
LADO_UM = 9.0
PX = 900
S = 3                                   # sobremuestreo
CREMA = (28, 34, 43)             # la tinta: trayectoria y contorno
ROJO = (216, 58, 43)
PANEL = (252, 251, 249)
BORDE = (198, 200, 202)
R_UM = 1.5


def a_px(x, y, centro):
    k = PX * S / LADO_UM
    return (PX * S / 2 + (x - centro[0]) * k, PX * S / 2 + (y - centro[1]) * k)


def ventana(nombre, x, y, centro=None, laser=False, cola=None, puntos=False, anillo=True, salto_max=1.0):
    x, y = np.asarray(x, float), np.asarray(y, float)
    if centro is None:
        centro = (0.5 * (np.nanmin(x) + np.nanmax(x)), 0.5 * (np.nanmin(y) + np.nanmax(y)))
    im = Image.new("RGBA", (PX * S, PX * S), (*PANEL, 255))
    d = ImageDraw.Draw(im, "RGBA")
    # retícula muy tenue cada 1 µm
    k = PX * S / LADO_UM
    for i in range(1, int(LADO_UM)):
        d.line([(i * k, 0), (i * k, PX * S)], fill=(0, 0, 0, 14), width=S)
        d.line([(0, i * k), (PX * S, i * k)], fill=(0, 0, 0, 14), width=S)
    capa = Image.new("RGBA", im.size, (0, 0, 0, 0))
    dc = ImageDraw.Draw(capa, "RGBA")
    pts = [a_px(a, b, centro) for a, b in zip(x, y)]
    n = len(pts)
    if puntos:                                    # atrapada: nube de posiciones
        for p in pts:
            if np.isfinite(p[0]):
                dc.ellipse([p[0] - 2.2 * S, p[1] - 2.2 * S, p[0] + 2.2 * S, p[1] + 2.2 * S], fill=(*CREMA, 130))
    else:
        cola = cola or n
        for i in range(1, n):
            # no se une lo que no se midió seguido: huecos, ni saltos de más de 1 µm en un cuadro
            if not (np.isfinite(x[i]) and np.isfinite(x[i - 1])) or np.hypot(x[i] - x[i - 1], y[i] - y[i - 1]) > salto_max:
                continue
            edad = min(1.0, (n - 1 - i) / cola)
            alfa = int(255 * (0.30 + 0.68 * (1 - edad) ** 1.8))
            dc.line([pts[i - 1], pts[i]], fill=(*CREMA, alfa), width=int(3.0 * S))
    medidos = [p for p in pts if np.isfinite(p[0])]
    pts, n = medidos, len(medidos)
    im.alpha_composite(capa)
    d = ImageDraw.Draw(im, "RGBA")
    if laser:
        c = a_px(0, 0, centro)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            d.line([(c[0] + dx * 26 * S, c[1] + dy * 26 * S), (c[0] + dx * 62 * S, c[1] + dy * 62 * S)],
                   fill=(*ROJO, 255), width=int(3.4 * S))
    if anillo and n:
        c, r = pts[-1], R_UM * k
        d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], outline=(*CREMA, 215), width=int(2.6 * S))
        d.ellipse([c[0] - 5 * S, c[1] - 5 * S, c[0] + 5 * S, c[1] + 5 * S], fill=(*CREMA, 255))
    # barra de escala: 2 µm
    y0 = PX * S - 46 * S
    d.line([(40 * S, y0), (40 * S + 2 * k, y0)], fill=(*CREMA, 235), width=int(3.4 * S))
    # borde
    d.rectangle([0, 0, PX * S - 1, PX * S - 1], outline=(*BORDE, 255), width=int(2.5 * S))
    os.makedirs(os.path.join(RECURSOS, "ventanas"), exist_ok=True)
    im.resize((PX, PX), Image.LANCZOS).save(os.path.join(RECURSOS, "ventanas", nombre + ".png"))


def main():
    with open(os.path.join(RECURSOS, "datos", "particula.json"), encoding="utf-8") as f:
        d = json.load(f)
    L = d["libre"]
    x, y = np.array(L["x_sin_deriva"]), np.array(L["y_sin_deriva"])
    centro = (float(np.mean(x[:900])), float(np.mean(y[:900])))
    for nombre, n in (("libre_1", 150), ("libre_2", 450), ("libre_3", 900), ("libre_4", 1400)):
        ventana(nombre, x[:n], y[:n], centro=centro)
    esc = {round(e["potencia_mW"], 2): e for e in d["trampa"]["escalones"]}
    for p, nombre in ((4.85, "trampa_4.85mW"), (2.31, "trampa_2.31mW"), (1.56, "trampa_1.56mW")):
        e = esc[p]
        ex, ey = np.array(e["x"], float), np.array(e["y"], float)
        ventana(nombre, ex - np.nanmean(ex), ey - np.nanmean(ey), centro=(0, 0), laser=True, puntos=True, anillo=False)
    for k in d["patadas"]:
        ventana(f"patada_{k['n']}", k["x"], k["y"], centro=(1.6, 0) if k["n"] != 1 else (2.6, 0), laser=True, cola=60, salto_max=9)
    s = d["suelta"]
    sx, sy = np.array(s["x"], float), np.array(s["y"], float)
    ventana("suelta", sx[:420], sy[:420], centro=(float(np.nanmean(sx[:420])) * 0.6, float(np.nanmean(sy[:420])) * 0.6))
    print(sorted(os.listdir(os.path.join(RECURSOS, "ventanas"))))


if __name__ == "__main__":
    main()
