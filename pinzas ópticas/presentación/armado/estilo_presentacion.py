"""El estilo de las figuras de la presentación (ver presentación/ESTILO_FIGURAS.md).

    import estilo_presentacion as E
    E.aplicar()                           # o E.aplicar_deck(): lo mismo, con la letra del deck de Google Slides
    fig, ax = E.figura(7.3, 4.2)          # en pulgadas: el tamaño con que va en la diapositiva
    ax.errorbar(x, y, dy, color=E.AZUL, fmt="o", **E.PUNTOS)
    ax.plot(xx, yy, **E.AJUSTE)
    E.guardar(fig, "1 - movimiento browniano/msd_promedio")
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "..", "recursos", "figuras")

# --- colores: los de la diapositiva
TINTA = "#1C222B"          # texto, y las curvas de ajuste o teóricas
GRIS = "#525B66"           # marco, marcas de los ejes
REGLA = "#D5D2CC"          # grilla
ROJO = "#D83A2B"           # reservado: solo lo que es el láser o la trampa
# series, siempre en este orden (probadas juntas: se distinguen también con daltonismo)
AZUL, OCRE, VERDE, ROSA = "#1D5E94", "#C27A12", "#3F9A6A", "#D9779F"
SERIES = (AZUL, OCRE, VERDE, ROSA)
MARCAS = ("o", "D", "s", "^")          # cada serie, además de su color, su marcador
# dos colores más: para x (violeta) e y (turquesa), en toda la presentación; y de adorno, cuando el color no identifica
# nada (las trayectorias de la animación)
VIOLETA, TURQUESA = "#7A5BA6", "#2E9BB0"

# --- marcas
PUNTOS = dict(ms=6.5, mew=0.9, mec="white", elinewidth=1.2, capsize=0, zorder=3)     # datos con barra de error
AJUSTE = dict(color=TINTA, lw=1.6, zorder=2)                                          # ajuste o curva teórica


# --- letra: DejaVu Serif viene con matplotlib, así que la figura sale igual en Windows, Linux y Mac sin instalar nada
LETRA = "DejaVu Serif"


def aplicar():
    plt.rcParams.update({
        "font.family": LETRA, "font.size": 11.5,
        "axes.labelsize": 11.5, "xtick.labelsize": 10.5, "ytick.labelsize": 10.5, "legend.fontsize": 10.5,
        "mathtext.fontset": "dejavuserif", "mathtext.default": "regular",
        "text.color": TINTA, "axes.labelcolor": TINTA, "xtick.labelcolor": TINTA, "ytick.labelcolor": TINTA,
        "axes.edgecolor": GRIS, "axes.linewidth": 0.8, "xtick.color": GRIS, "ytick.color": GRIS,
        "xtick.major.size": 3.5, "ytick.major.size": 3.5, "xtick.major.width": 0.8, "ytick.major.width": 0.8,
        "xtick.minor.size": 2, "ytick.minor.size": 2, "xtick.minor.width": 0.6, "ytick.minor.width": 0.6,
        "axes.grid": True, "grid.color": REGLA, "grid.linewidth": 0.6, "axes.axisbelow": True,
        "figure.facecolor": "none", "axes.facecolor": "none", "savefig.facecolor": "none",
        "legend.frameon": False, "legend.handletextpad": 0.5, "legend.borderaxespad": 0.6, "legend.labelspacing": 0.45,
        "lines.solid_capstyle": "round", "lines.solid_joinstyle": "round",
        "axes.unicode_minus": True, "svg.fonttype": "none",
    })


def aplicar_deck():
    """El mismo estilo con la letra del deck de Google Slides, para las figuras de figuras_del_deck.py: 12 pt en los
    ejes y 11 pt en marcas y leyenda. Sitka viene con Windows; si no está (Linux), la de respaldo es Arial o Liberation
    Sans (las mismas medidas que Arial). El .svg igual pide Sitka primero (svg.fonttype "none")."""
    from matplotlib import font_manager
    sitka = "C:/Windows/Fonts/SitkaVF.ttf"
    if os.path.exists(sitka):
        font_manager.fontManager.addfont(sitka)
    nombres = {f.name for f in font_manager.fontManager.ttflist}
    aplicar()
    plt.rcParams.update({
        "font.family": ["Sitka", "Cambria Math", "Arial", "Liberation Sans", "DejaVu Sans"], "font.size": 12,
        "axes.labelsize": 12, "xtick.labelsize": 11, "ytick.labelsize": 11, "legend.fontsize": 11,
        "mathtext.fontset": "custom", "mathtext.rm": "Sitka", "mathtext.it": "Sitka:italic", "mathtext.default": "regular",
    })
    if "Sitka" not in nombres:
        letra = next((n for n in ("Arial", "Liberation Sans") if n in nombres), None)
        if letra:
            plt.rcParams.update({"mathtext.rm": letra, "mathtext.it": letra + ":italic"})
        else:
            plt.rcParams.update({"mathtext.fontset": "dejavusans"})


def figura(ancho, alto):
    """Una figura del tamaño (en pulgadas) con que va en la diapositiva: así el cuerpo de la letra es el de verdad."""
    return plt.subplots(figsize=(ancho, alto), layout="constrained")


def guardar(fig, nombre):
    ruta = os.path.join(SALIDA, nombre)
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    fig.savefig(ruta + ".png", dpi=300, transparent=True)
    fig.savefig(ruta + ".svg", transparent=True)
    plt.close(fig)
    print("escrita", nombre)
