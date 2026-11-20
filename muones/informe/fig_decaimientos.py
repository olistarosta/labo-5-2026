"""Figuras y números de la sección de vida media del informe (decaimientos de muones).

Todo con la misma ventana de tiempo entre pulsos, de 60 a 1400 ns:
  1. todos los decaimientos, ajuste de una exponencial;
  2. los que frenan en el hierro (entrada en u1 y u2) y los que frenan en el módulo 3
     (entrada en los tres), cada grupo con una y dos exponenciales, en una sola figura.

El análisis está en analisis/dos_casos.py; acá solo se hacen las figuras y se imprimen
los números que van en el texto y en la tabla (seccion_decaimientos.tex). Las figuras
se guardan en esta carpeta. Las tres usan los mismos intervalos (dos_casos.N_BINS, de
84 ns, 16 intervalos iguales): el ajuste no los usa. Con intervalos más finos el exceso a tiempos
cortos del hierro se ve más, pero los puntos del módulo 3 fluctúan demasiado.

Uso:  python fig_decaimientos.py             -> solo las figuras
      python fig_decaimientos.py --numeros   -> además imprime todos los números (tarda unos
                                                minutos, por las muestras simuladas)
"""
import sys
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "analisis"))
import decaimientos as dec
import dos_casos as dc

DATOS, SERIE_2, AJUSTE = "#2A9D8F", "#E76F51", "#264653"


def figura(x, p1, p2=None, archivo=None):
    """Histograma del tiempo entre pulsos con el ajuste de una exponencial y, si se pasa p2, de dos."""
    bordes = np.linspace(dc.A, dc.B, dc.N_BINS + 1)
    cuentas, ancho = np.histogram(x, bordes)[0], bordes[1] - bordes[0]
    t = np.linspace(dc.A, dc.B, 500)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(t, len(x) * ancho * dc.dens(t, np.asarray(p1)), color=AJUSTE, lw=2, zorder=2,
            label="Ajuste exponencial" if p2 is None else "Una exponencial")
    if p2 is not None:
        ax.plot(t, len(x) * ancho * dc.dens(t, p2), color=SERIE_2, lw=2, ls="--", zorder=2,
                label="Dos exponenciales")
    ax.errorbar(0.5 * (bordes[1:] + bordes[:-1]), cuentas, yerr=np.sqrt(cuentas), fmt="o", ms=7,
                capsize=3, elinewidth=1.6, capthick=1.6, mew=1.6, color=DATOS, mfc=DATOS, mec=DATOS,
                zorder=3, label="Decaimientos")
    ax.set_xlabel(r"Tiempo entre pulsos $\Delta t$ [ns]")
    ax.set_ylabel("Número de eventos")          # por intervalo; el ancho va en el pie de figura
    ax.set_xlim(0, 1450)
    ax.set_xticks(np.arange(0, 1401, 200))
    ax.set_ylim(0, None)
    ax.legend(loc="upper right", facecolor="white", framealpha=0.9)
    fig.tight_layout()
    if archivo is not None:
        fig.savefig(AQUI / f"{archivo}.pdf", bbox_inches="tight")
        fig.savefig(AQUI / f"{archivo}.png", bbox_inches="tight", dpi=300)
    plt.close(fig)


def figura_grupos(grupos, archivo):
    """Los dos grupos en una sola figura, uno al lado del otro, con (a) y (b) adentro.

    `grupos` = [(tiempos, p1, p2), ...] en el orden hierro, módulo 3. La figura va a todo
    el ancho del texto, por eso la leyenda (común, arriba) usa letra de 12 pt.
    """
    bordes = np.linspace(dc.A, dc.B, dc.N_BINS + 1)
    ancho = bordes[1] - bordes[0]
    t = np.linspace(dc.A, dc.B, 500)
    fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.7))
    for ax, letra, (x, p1, p2) in zip(axs, "ab", grupos):
        cuentas = np.histogram(x, bordes)[0]
        l1, = ax.plot(t, len(x) * ancho * dc.dens(t, np.asarray(p1)), color=AJUSTE, lw=2, zorder=2)
        l2, = ax.plot(t, len(x) * ancho * dc.dens(t, p2), color=SERIE_2, lw=2, ls="--", zorder=2)
        pts = ax.errorbar(0.5 * (bordes[1:] + bordes[:-1]), cuentas, yerr=np.sqrt(cuentas), fmt="o", ms=7,
                          capsize=3, elinewidth=1.6, capthick=1.6, mew=1.6, color=DATOS, mfc=DATOS, mec=DATOS,
                          zorder=3)
        ax.set_xlabel(r"Tiempo entre pulsos $\Delta t$ [ns]")
        ax.set_xlim(0, 1450)
        ax.set_xticks(np.arange(0, 1401, 400))
        ax.set_ylim(0, None)
        ax.text(0.03, 0.07, f"({letra})", transform=ax.transAxes, ha="left", va="bottom", fontsize=14,
                fontweight="bold")
    axs[0].set_ylabel("Número de eventos")      # por intervalo; el ancho va en el pie de figura
    fig.legend([pts, l1, l2], ["Decaimientos", "Una exponencial", "Dos exponenciales"], loc="upper center",
               ncol=3, fontsize=12, facecolor="white", framealpha=0.9, columnspacing=1.8,
               bbox_to_anchor=(0.53, 1.0))
    fig.tight_layout(w_pad=1.6, rect=(0, 0, 1, 0.93))
    fig.savefig(AQUI / f"{archivo}.pdf", bbox_inches="tight")
    fig.savefig(AQUI / f"{archivo}.png", bbox_inches="tight", dpi=300)
    plt.close(fig)


def main():
    dc.estilo()
    grupos = dc.cargar_grupos()

    # 1. todos los decaimientos
    ev = dec.cargar_indice()
    tab = dec.tabla_eventos(ev)
    sel = dec.combinar(dec.armar_filtros(tab, dt_rango=(dc.A, dc.B), a_tardio_min=dc.A_TARDIO_MIN), dc.FILTROS)
    x = tab.loc[sel, "dt"].to_numpy()
    una = dec.ajustar_vida_media(x, (dc.A, dc.B))
    c, g, p = dc.chi2_binado(x, (una["tau"],))
    print(f"{len(tab)} eventos registrados; ventana de {dc.A:.0f} a {dc.B:.0f} ns")
    print(f"TODOS: {una['n']} decaimientos, tau = {una['tau']:.0f} ns (+{una['err_mas']:.0f} / -{una['err_menos']:.0f}),"
          f" chi2 = {c:.1f} / {g} (p = {p:.2f})")
    print(f"   suma de los dos grupos: {sum(len(v) for v in grupos.values())}")
    figura(x, (una["tau"],), archivo="decaimientos_todos")

    # 2 y 3. los dos grupos: primero las figuras (rápido), después los números
    figura_grupos([(x, (dec.ajustar_vida_media(x, (dc.A, dc.B))["tau"],), dc.ajustar_dos(x).x)
                   for x in grupos.values()], "decaimientos_grupos")
    print("figuras guardadas en", AQUI)
    if "--numeros" in sys.argv:              # incluye las muestras simuladas: tarda unos minutos
        for nombre, x in grupos.items():
            dc.imprimir(nombre, dc.analizar(x))


if __name__ == "__main__":
    main()
