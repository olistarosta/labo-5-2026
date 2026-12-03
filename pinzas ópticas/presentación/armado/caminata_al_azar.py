"""Animación de la caminata al azar: doce microesferas libres que salen del mismo punto y se abren.

Son trayectorias medidas, no una simulación: las seis partículas libres de tamaño nominal con la
trayectoria más larga de BROWNIANO 2 y las seis de LASER 5 (lejos del láser), las dos del 12/11.
De cada una se toma el primer tramo de 60 s sin huecos, se le saca su deriva (una recta ajustada
a toda su trayectoria) y se la traslada al origen.

Los 60 s se pasan en 10 s (×6) y el último cuadro queda quieto un momento.

Salida: C:/datos_pinzas/PRESENTACION/caminata_al_azar.mp4 y recursos/portadas de video/caminata_al_azar.png
Uso (desde «pinzas ópticas/»):  python presentación/armado/caminata_al_azar.py
        (después, miniaturas.py para la tapa en jpg)
"""
import os
import subprocess
import sys

import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
PINZAS = os.path.abspath(os.path.join(AQUI, "..", ".."))
sys.path.insert(0, AQUI)
import estilo_presentacion as E   # noqa: E402

SALIDA = os.path.join(os.environ.get("PINZAS_DATOS", "C:/datos_pinzas"), "PRESENTACION")
PORTADAS = os.path.join(AQUI, "..", "recursos", "portadas de video")
RESULTADOS = os.path.join(PINZAS, "1 - movimiento browniano", "resultados")
DURACION, VELOCIDAD, FPS, QUIETO = 60.0, 6, 30, 1.5        # s de medición, cuántas veces más rápido, cuadros por s, s finales quietos
LADO = 1080                                                 # px del video (cuadrado)
PULGADAS = 4.5                                              # el lado con que va en la diapositiva: así la letra de los ejes mide lo que dice
PAPEL = "#F6F4F0"                                           # el fondo del video: el de la tarjeta de las figuras


def tramos():
    lib = pd.read_csv(os.path.join(RESULTADOS, "todas_particulas.csv"))
    lib = lib[(lib.motivo == "libre") & (lib.clase == "nominal")]
    reloj = np.arange(0, DURACION + 1e-9, 0.05)
    out = []
    for grabacion in ("BROWNIANO 2", "LASER 5"):
        t = pd.read_csv(os.path.join(PINZAS, "datos", grabacion, "trayectorias.csv"))
        dt = np.median(np.diff(np.sort(t.t_s.unique())))
        hechas = 0
        for pid in lib[lib.grabacion == grabacion].sort_values("cuadros", ascending=False).particula:
            s = t[(t.particula == pid) & t.x_px.notna() & (t.colision == 0)]
            x = s.x_um.values - np.polyval(np.polyfit(s.t_s, s.x_um, 1), s.t_s)            # sin la deriva
            y = -(s.y_um.values - np.polyval(np.polyfit(s.t_s, s.y_um, 1), s.t_s))         # y hacia arriba
            n = int(np.ceil(DURACION / dt)) + 1
            seguidos = np.flatnonzero(np.convolve(np.diff(s.cuadro.values) == 1, np.ones(n - 1), "valid") == n - 1)
            if not len(seguidos):
                continue
            k = seguidos[0]
            tt = s.t_s.values[k:k + n] - s.t_s.values[k]
            out.append((np.interp(reloj, tt, x[k:k + n] - x[k]), np.interp(reloj, tt, y[k:k + n] - y[k])))
            hechas += 1
            if hechas == 6:
                break
    return reloj, out


def main():
    E.aplicar()
    # la letra del cuerpo de las diapositivas (Arial), al tamaño de las figuras a medida (correcciones/figuras_a_medida.py)
    E.plt.rcParams.update({"font.family": ["Arial", "DejaVu Sans"], "font.size": 11, "axes.labelsize": 11, "xtick.labelsize": 10, "ytick.labelsize": 10})
    reloj, tr = tramos()
    tope = np.ceil(max(np.abs(np.r_[x, y]).max() for x, y in tr) + 0.5)
    print(len(tr), "trayectorias; ejes +-%d um" % tope)

    fig = E.plt.figure(figsize=(PULGADAS, PULGADAS), dpi=LADO / PULGADAS, facecolor=PAPEL)
    ax = fig.add_axes([0.135, 0.115, 0.84, 0.84])
    ax.set_xlim(-tope, tope)
    ax.set_ylim(-tope, tope)
    ax.set_aspect("equal")
    ax.set_xlabel("x [µm]")
    ax.set_ylabel("y [µm]", labelpad=2)
    ax.xaxis.set_major_locator(E.plt.MultipleLocator(5))
    ax.yaxis.set_major_locator(E.plt.MultipleLocator(5))
    colores = E.SERIES + (E.VIOLETA, E.TURQUESA)
    lineas = [ax.plot([], [], "-", color=colores[n % 6], lw=1.0, alpha=0.9, zorder=3)[0] for n in range(len(tr))]
    puntas = [ax.plot([], [], "o", color=colores[n % 6], ms=6, mec="white", mew=0.9, zorder=4)[0] for n in range(len(tr))]
    tiempo = ax.text(0.03, 0.965, "", transform=ax.transAxes, ha="left", va="top", fontsize=11)

    os.makedirs(SALIDA, exist_ok=True)
    ruta = os.path.join(SALIDA, "caminata_al_azar.mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{LADO}x{LADO}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "slow", "-movflags", "+faststart", ruta], stdin=subprocess.PIPE)
    n_mov = int(DURACION / VELOCIDAD * FPS)
    for k in range(n_mov + int(QUIETO * FPS)):
        t = min(k / (n_mov - 1), 1.0) * DURACION
        j = max(int(np.searchsorted(reloj, t, side="right")), 1)
        for (x, y), l, p in zip(tr, lineas, puntas):
            l.set_data(x[:j], y[:j])
            p.set_data([x[j - 1]], [y[j - 1]])
        tiempo.set_text("t = %2.0f s" % t)
        fig.canvas.draw()
        cuadro = np.asarray(fig.canvas.buffer_rgba())[..., :3]
        assert cuadro.shape[:2] == (LADO, LADO), cuadro.shape
        ff.stdin.write(np.ascontiguousarray(cuadro).tobytes())
    ff.stdin.close()
    ff.wait()
    os.makedirs(PORTADAS, exist_ok=True)
    fig.savefig(os.path.join(PORTADAS, "caminata_al_azar.png"), facecolor=PAPEL)
    print("escrito", ruta, "(%.1f MB)" % (os.path.getsize(ruta) / 1e6))


if __name__ == "__main__":
    main()
