"""Esquema de la presentación (no es un gráfico de datos: no sigue ESTILO_FIGURAS.md).

  trampa.png             por qué atrapa: haz enfocado, fuerza restitutiva y pozo

Los rótulos van aparte, en trampa.json, y armar.js los pone como cuadros de texto.
El montaje no tiene esquema: se muestra con el modelo 3D (laboratorio_blender.py).

Salida: recursos/esquemas/.   Uso (desde «pinzas ópticas/»):  python presentación/armado/esquemas.py
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "..", "recursos", "esquemas")
CREMA = "#1c222b"                          # tinta: el trazo de los componentes
GRIS = "#6f7782"
TENUE = "#cfd2d4"
ROJO = "#d83a2b"
PANEL = "#ffffff"


def lienzo(ancho, alto):
    fig = plt.figure(figsize=(ancho / 10, alto / 10), dpi=240)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, ancho)
    ax.set_ylim(0, alto)
    ax.axis("off")
    fig.patch.set_alpha(0)
    return fig, ax


def guardar(fig, nombre, rotulos, ancho, alto):
    os.makedirs(SALIDA, exist_ok=True)
    fig.savefig(os.path.join(SALIDA, nombre + ".png"), transparent=True)
    fig.savefig(os.path.join(SALIDA, nombre + ".svg"), transparent=True)
    plt.close(fig)
    with open(os.path.join(SALIDA, nombre + ".json"), "w", encoding="utf-8") as f:
        json.dump({"ancho": ancho, "alto": alto,
                   "rotulos": [{"x": round(x / ancho, 4), "y": round(1 - y / alto, 4), "texto": t, "donde": d, **k}
                               for x, y, t, d, k in rotulos]}, f, ensure_ascii=False, indent=1)
    print("escrito", nombre)


def trampa():
    W, H = 100, 46
    fig, ax = lienzo(W, H)
    R = []
    # ---- izquierda: el haz enfocado visto de costado, con la partícula corrida del eje
    cx, cy = 22, 23
    # intensidad de un haz gaussiano: I ∝ (w0/w)² exp(−2 x²/w²)
    xx, zz = np.meshgrid(np.linspace(-17, 17, 500), np.linspace(-21, 21, 620))
    w = 1.5 * np.sqrt(1 + (zz / 2.4) ** 2)
    inten = (1.5 / w) ** 2 * np.exp(-2 * xx ** 2 / w ** 2)
    borde = np.clip((21 - np.abs(zz)) / 6, 0, 1)
    rgba = np.zeros(inten.shape + (4,))
    rgba[..., 0], rgba[..., 1], rgba[..., 2] = 0.847, 0.227, 0.169
    rgba[..., 3] = np.clip(inten ** 0.42, 0, 1) * 0.9 * borde
    ax.imshow(rgba, extent=(cx - 17, cx + 17, cy - 21, cy + 21), origin="lower", zorder=2, interpolation="bilinear")
    bx, by, br = cx + 6.2, cy - 1.2, 4.6
    ax.add_patch(Circle((bx, by), br, fc=PANEL, ec=CREMA, lw=1.2, alpha=0.80, zorder=4))
    ax.plot([cx - 2.2, cx + 2.2], [cy, cy], color=CREMA, lw=0.9, zorder=5)
    ax.plot([cx, cx], [cy - 2.2, cy + 2.2], color=CREMA, lw=0.9, zorder=5)
    ax.annotate("", xy=(cx + 0.9, by), xytext=(bx, by), zorder=7,
                arrowprops=dict(arrowstyle="-|>,head_length=0.7,head_width=0.3", color=CREMA, lw=1.8))
    ax.annotate("", xy=(bx, by - 8.4), xytext=(bx, by), zorder=7,
                arrowprops=dict(arrowstyle="-|>,head_length=0.6,head_width=0.26", color=GRIS, lw=1.3))
    ax.annotate("", xy=(cx, 37), xytext=(cx, 45.5), zorder=7,
                arrowprops=dict(arrowstyle="-|>,head_length=0.6,head_width=0.26", color=ROJO, lw=1.3))
    R += [(cx + 2.2, 44.4, "láser", "derecha", {"color": "rojo"}),
          (bx + 0.5, by + br + 0.9, "fuerza de gradiente", "arriba", {}),
          (bx + 1.2, by - 7.6, "fuerza de dispersión", "derecha", {"color": "gris"}),
          (cx - 3.2, cy, "foco", "izquierda", {"color": "gris"})]

    # ---- derecha: el pozo. Gaussiano, como el que se ajustó (ancho 1.14 µm), parábola cerca del centro
    x0, y0, sx, sy = 72, 37, 8.2, 26
    xs = np.linspace(-3.3, 3.3, 300)
    U = -np.exp(-xs ** 2 / (2 * 1.14 ** 2))
    ax.plot([x0 - 3.3 * sx, x0 + 3.3 * sx], [y0, y0], color=TENUE, lw=0.9, zorder=1)
    ax.plot(x0 + xs * sx, y0 + U * sy, color=CREMA, lw=1.8, zorder=4)
    par = xs[np.abs(xs) < 1.25]
    ax.plot(x0 + par * sx, y0 + (-1 + par ** 2 / (2 * 1.14 ** 2)) * sy, color=ROJO, lw=1.3, ls=(0, (3, 2)), zorder=3)
    ax.add_patch(Circle((x0, y0 - sy + 1.9), 1.9, fc=PANEL, ec=CREMA, lw=1.2, zorder=6))
    ax.annotate("", xy=(x0 + 3.3 * sx + 1.5, y0 - sy - 3.2), xytext=(x0 - 3.3 * sx, y0 - sy - 3.2),
                arrowprops=dict(arrowstyle="-|>,head_length=0.5,head_width=0.22", color=GRIS, lw=0.9))
    R += [(x0 + 3.3 * sx, y0 - sy - 5.6, "posición x", "izquierda_de", {"color": "gris"}),
          (x0 - 3.3 * sx, y0 + 2.6, "energía potencial U(x)", "derecha", {"color": "gris"}),
          (x0 + 1.75 * sx, y0 - 0.78 * sy, "cerca del centro,\nuna parábola", "derecha", {"color": "rojo"})]
    guardar(fig, "trampa", R, W, H)


if __name__ == "__main__":
    trampa()
