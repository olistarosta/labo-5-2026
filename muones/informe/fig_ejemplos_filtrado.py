"""Figura de la sección de filtrado del informe: dos decaimientos de ejemplo, anotados.

  (a) decaimiento de un muón que frena en el hierro (entrada en los módulos 1 y 2);
  (b) decaimiento de un muón que frena en el módulo 3 (entrada en los tres).

Los dos eventos van uno al lado del otro y cada módulo tiene su propia fila, con el
eje de tensión en mV (el mismo para todas las filas). La curva clara es la traza
cruda y la oscura, la suavizada con un promedio de 10 ns, que es sobre la que se
buscan los pulsos y se miden las amplitudes. Colores de los módulos: los de
figuras/fig_evento_tof.py. La figura es ancha (va a todo el ancho del texto), por eso
las anotaciones usan letra de 12 pt.

Uso:  python fig_ejemplos_filtrado.py   -> ejemplos_filtrado.pdf y .png en esta carpeta
"""
import sys
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "analisis"))
import decaimientos as dec
import dos_casos as dc

COLOR = ("#2A9D8F", "#E76F51", "#4C72B0")        # módulos 1, 2 y 3
GRIS = "#264653"
UMBRAL = dc.A_TARDIO_MIN                          # amplitud mínima del segundo pulso [mV]
FS = 12                                           # letra de las anotaciones
CAJA = dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.9)
Y_NOTA = -128                                     # altura de las notas dentro de cada fila [mV]

# (corrida, archivo, número de evento)
EVENTOS = {"a": ("run_20261002_135657", 742, 287829),
           "b": ("run_20261023_134533", 872, 196081)}


def indice(tab, run, idx, num):
    return int(np.flatnonzero((tab["run"] == run) & (tab["idx"] == idx) & (tab["num"] == num))[0])


def nota(ax, texto, xy, xytext):
    ax.annotate(texto, xy=xy, xytext=xytext, ha="center", va="center", fontsize=FS, color=GRIS, zorder=6,
                arrowprops=dict(arrowstyle="->", color=GRIS, lw=1.1, shrinkA=2, shrinkB=3), bbox=CAJA)


def columna(axs, ev, tab, i, letra, fila_dt, x_dt=None):
    """Dibuja un evento: una fila por módulo. Devuelve lo que hace falta para anotar."""
    t, v = ev.onda(i)
    x, xs, _ = dec.senales(v)
    fila = tab.iloc[i]
    t0, tt, c_tar = fila["t0"], fila["t_tardio"], int(fila["canal_tardio"]) - 1
    for c, ax in enumerate(axs):
        ax.axvline(t0, color=GRIS, ls=":", lw=1.2, zorder=2)
        ax.plot(t, x[:, c], color=COLOR[c], lw=0.6, alpha=0.35, zorder=3)
        ax.plot(t, xs[:, c], color=COLOR[c], lw=1.5, zorder=4)
        ax.set_xlim(0, 1700)
        ax.set_xticks(np.arange(0, 1601, 400))
        ax.set_ylim(-195, 60)
        ax.set_yticks([-100, 0])
    # umbral del segundo pulso, en el módulo donde aparece
    axs[c_tar].plot([tt - 150, tt + 150], [-UMBRAL] * 2, color=GRIS, ls="--", lw=1.2, zorder=5)
    # tiempo entre los dos pulsos, en la fila del último módulo donde se vio al muón
    ax = axs[fila_dt]
    ax.annotate("", xy=(tt, -168), xytext=(t0, -168), zorder=6,
                arrowprops=dict(arrowstyle="<->", color=GRIS, lw=1.3, shrinkA=0, shrinkB=0))
    ax.text(x_dt if x_dt is not None else 0.5 * (t0 + tt), -128, rf"$\Delta t$ = {tt - t0:.0f} ns", ha="center",
            va="center", fontsize=FS, color=GRIS, zorder=6, bbox=CAJA)
    axs[0].text(35, -150, f"({letra})", ha="left", va="center", fontsize=14, fontweight="bold")
    axs[-1].set_xlabel(r"Tiempo $t$ [ns]")
    return t0, tt, c_tar


def main():
    dc.estilo()
    ev = dec.cargar_indice()
    tab = dec.tabla_eventos(ev)
    fig, axs = plt.subplots(3, 2, figsize=(11.5, 5.8), sharex=True, sharey=True)

    # ---------------------------------------------------------------- (a) frena en el hierro
    i = indice(tab, *EVENTOS["a"])
    t0, tt, c = columna(axs[:, 0], ev, tab, i, "a", fila_dt=1)
    print("a:", tab.iloc[i][["patron_ent", "dt", "a_tardio", "canal_tardio"]].to_dict())
    nota(axs[2, 0], "Sin pulso de entrada:\nfrenó en el hierro", (t0, -6), (t0 + 290, Y_NOTA))
    nota(axs[c, 0], "Electrón del\ndecaimiento", (tt + 12, -105), (tt + 340, Y_NOTA))
    for k in range(3):
        axs[k, 0].set_ylabel(f"Módulo {k + 1}", color=COLOR[k])

    # ---------------------------------------------------------------- (b) frena en el módulo 3
    i = indice(tab, *EVENTOS["b"])
    t0b = tab["t0"].iloc[i]
    t0, tt, c = columna(axs[:, 1], ev, tab, i, "b", fila_dt=2, x_dt=t0b + 635)
    print("b:", tab.iloc[i][["patron_ent", "dt", "a_tardio", "canal_tardio"]].to_dict())
    nota(axs[2, 1], "El muón cruzó\nel hierro", (t0 + 16, -95), (t0 + 320, -72))
    nota(axs[c, 1], "Electrón del\ndecaimiento", (tt + 12, -100), (tt + 340, Y_NOTA))

    gris = "0.35"
    fig.legend([Line2D([], [], color=gris, lw=0.8, alpha=0.5), Line2D([], [], color=gris, lw=1.6),
                Line2D([], [], color=GRIS, ls=":", lw=1.2), Line2D([], [], color=GRIS, ls="--", lw=1.2)],
               ["Traza cruda", "Traza suavizada", "Entrada del muón", "Umbral del segundo pulso"],
               loc="upper center", ncol=4, fontsize=FS, facecolor="white", framealpha=0.9, columnspacing=1.6,
               handlelength=1.8, bbox_to_anchor=(0.54, 1.0))
    fig.supylabel("Tensión [mV]", fontsize=14, x=0.012)
    fig.tight_layout(w_pad=1.4, h_pad=0.25, rect=(0.012, 0, 1, 0.94))
    fig.savefig(AQUI / "ejemplos_filtrado.pdf", bbox_inches="tight")
    fig.savefig(AQUI / "ejemplos_filtrado.png", bbox_inches="tight", dpi=300)
    print("guardada en", AQUI / "ejemplos_filtrado.pdf")


if __name__ == "__main__":
    main()
