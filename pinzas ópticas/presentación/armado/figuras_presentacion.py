"""Las figuras de la presentación, rehechas desde las tablas de resultados del análisis.

No recalcula nada: lee los CSV de <objetivo>/resultados/ (y las trayectorias de datos/) y los
dibuja con el estilo de la presentación (presentación/ESTILO_FIGURAS.md, estilo_presentacion.py).
Cada función es una figura y dice arriba de qué tabla sale.

Salida: presentación/recursos/figuras/<objetivo>/<nombre>.png (300 dpi, fondo transparente) y .svg
Uso (desde «pinzas ópticas/»):
    python presentación/armado/figuras_presentacion.py               todas
    python presentación/armado/figuras_presentacion.py msd_promedio  una sola (el nombre de la función)
"""
import os
import sys

import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
PINZAS = os.path.abspath(os.path.join(AQUI, "..", ".."))
sys.path.insert(0, AQUI)
import estilo_presentacion as E   # noqa: E402

UM_POR_PX = 0.09461
KT = 4.089e-21                    # J, a 23 °C (el del análisis)
O0, O1, O2, O3 = "0 - calibración y precisión", "1 - movimiento browniano", "2 - potencial con patadas", "3 - potencial con barrido de potencias"


def tabla(objetivo, nombre):
    return pd.read_csv(os.path.join(PINZAS, objetivo, "resultados", nombre))


def trayectorias(grabacion):
    return pd.read_csv(os.path.join(PINZAS, "datos", grabacion, "trayectorias.csv"))


def sin_recta(t, v):
    """La serie sin su recta: lo que queda después de sacar la deriva."""
    return v - np.polyval(np.polyfit(t, v, 1), t)


# ------------------------------------------------------------------ 0 · precisión
def quieta_en_el_tiempo():
    """Una partícula pegada al vidrio (la 164 de BARRIDO 1): lo que se mueve es el error de medición.
    Tabla: resolucion_quietas.csv (qué cuadros) y datos/BARRIDO 1/trayectorias.csv."""
    q = tabla(O0, "resolucion_quietas.csv")
    q = q[q.particula == 164].iloc[0]
    t = trayectorias("BARRIDO 1")
    s = t[(t.particula == 164) & (t.cuadro >= q.cuadro_ini) & (t.cuadro <= q.cuadro_fin) & t.x_px.notna() & (t.colision == 0)]
    fig, ax = E.figura(7.1, 4.0)
    nm = 1000 * UM_POR_PX
    for col, color, marca, nombre in (("x_px", E.AZUL, "o", "Centro medido en x"), ("y_px", E.OCRE, "D", "Centro medido en y")):
        ax.plot(s.t_s - s.t_s.iloc[0], sin_recta(s.cuadro, s[col]) * nm, marca, ms=3.2, color=color, mec="none", alpha=0.85, zorder=3, label=nombre)
    for y in (nm / 2, -nm / 2):
        ax.axhline(y, **E.AJUSTE, label="Medio píxel" if y > 0 else None)
    ax.set_xlabel("Tiempo [s]")
    ax.set_ylabel("Posición medida [nm]")
    ax.set_ylim(-75, 95)
    ax.legend(loc="upper center", ncol=3, markerscale=1.8, columnspacing=1.6)
    E.guardar(fig, O0 + "/quieta_en_el_tiempo")


# ------------------------------------------------------------------ 1 · browniano
def trayectorias_libres():
    """Seis microesferas libres de tamaño nominal durante unos 5 s, cada una en su casilla, a la misma escala y de un color.
    Tablas: todas_particulas.csv (cuáles son libres y nominales) y las trayectorias de BROWNIANO 2 y LASER 5
    (las tres más largas de cada una; a cada una se le saca su deriva, una recta ajustada a toda su trayectoria).
    El color no significa nada: es para distinguirlas."""
    lib = tabla(O1, "todas_particulas.csv")
    lib = lib[(lib.motivo == "libre") & (lib.clase == "nominal")]
    PASOS, COLUMNAS, CASILLA = 60, 3, 2.2                                    # cuadros por trayectoria, casillas por fila, lado de la casilla [µm]
    tramos = []
    for grabacion in ("BROWNIANO 2", "LASER 5"):
        t = trayectorias(grabacion)
        for pid in lib[lib.grabacion == grabacion].sort_values("cuadros", ascending=False).particula.iloc[:3]:
            s = t[(t.particula == pid) & t.x_px.notna() & (t.colision == 0)]
            x, y = sin_recta(s.t_s, s.x_um).values, -sin_recta(s.t_s, s.y_um).values          # y hacia arriba
            seguidos = np.flatnonzero(np.convolve(np.diff(s.cuadro.values) == 1, np.ones(PASOS - 1), "valid") == PASOS - 1)
            k = seguidos[0]                                                                  # el primer tramo de 60 cuadros sin huecos
            tramos.append((x[k:k + PASOS] - x[k], y[k:k + PASOS] - y[k]))
    filas = int(np.ceil(len(tramos) / COLUMNAS))
    fig, ax = E.figura(5.9, 5.9 * (filas * CASILLA + 0.55) / (COLUMNAS * CASILLA))
    colores = E.SERIES + (E.VIOLETA, E.TURQUESA)
    for n, (x, y) in enumerate(tramos):
        ox, oy = (n % COLUMNAS + 0.5) * CASILLA, -(n // COLUMNAS + 0.5) * CASILLA
        medio_x, medio_y = (x.max() + x.min()) / 2, (y.max() + y.min()) / 2                  # centrada en su casilla
        ax.add_patch(E.plt.Rectangle((ox - CASILLA / 2, oy - CASILLA / 2), CASILLA, CASILLA, fc="none", ec=E.REGLA, lw=0.8))
        ax.plot(ox + x - medio_x, oy + y - medio_y, "-o", color=colores[n % len(colores)], lw=1.2, ms=2.6, mec="none", zorder=3)
        ax.plot(ox - medio_x, oy - medio_y, "o", ms=6, color=E.TINTA, mec="white", mew=0.9, zorder=4)
    y_barra = -filas * CASILLA - 0.3
    ax.plot([0, 1], [y_barra, y_barra], color=E.TINTA, lw=1.6, solid_capstyle="butt")
    ax.text(1.15, y_barra, "1 µm", va="center", fontsize=11)
    ax.set_xlim(-0.03, COLUMNAS * CASILLA + 0.03)
    ax.set_ylim(-filas * CASILLA - 0.55, 0.03)
    ax.set_aspect("equal")
    ax.axis("off")
    E.guardar(fig, O1 + "/trayectorias_libres")


CLASES = (("nominal", "Partículas nominales"), ("intermedia", "Partículas intermedias"), ("chica", "Partículas chicas"))


def msd_promedio():
    """Desplazamiento cuadrático medio promedio por tamaño aparente (muestra del 12/11). Tabla: todas_msd_promedio.csv.
    Las rectas son un ajuste lineal pesado a los puntos de la figura."""
    m = tabla(O1, "todas_msd_promedio.csv")
    m = m[m.muestra == "12/11"]
    fig, ax = E.figura(7.3, 4.2)
    tt = np.array([0, 1.45])
    for (clase, nombre), color, marca in zip(CLASES, E.SERIES, E.MARCAS):
        s = m[m.clase == clase]
        ax.plot(tt, np.polyval(np.polyfit(s.retardo_s, s.msd_um2, 1, w=1 / s.err_msd_um2), tt), **E.AJUSTE,
                label="Ajuste lineal" if clase == "nominal" else None)
        ax.errorbar(s.retardo_s, s.msd_um2, s.err_msd_um2, fmt=marca, color=color, label=nombre, **E.PUNTOS)
    ax.set_xlabel("Retardo τ [s]")
    ax.set_ylabel("Desplazamiento cuadrático medio [µm²]")
    ax.set_xlim(0, 1.48)
    ax.set_ylim(0, None)
    h, e = ax.get_legend_handles_labels()
    ax.legend(h[1:] + h[:1], e[1:] + e[:1], loc="upper left")
    E.guardar(fig, O1 + "/msd_promedio")


def histograma_pasos():
    """Histograma de los pasos entre cuadros, cada uno dividido por el desvío de su partícula (12/11). Tabla: todas_histograma_pasos.csv."""
    h = tabla(O1, "todas_histograma_pasos.csv")
    h = h[h.muestra == "12/11"]
    fig, ax = E.figura(7.3, 4.2)
    zz = np.linspace(-5, 5, 300)
    ax.plot(zz, np.exp(-zz ** 2 / 2) / np.sqrt(2 * np.pi), **E.AJUSTE, label="Gaussiana")
    for k, ((clase, nombre), color, marca) in enumerate(zip(CLASES, E.SERIES, E.MARCAS)):
        s = h[(h.clase == clase) & (h.pasos > 0)]
        ax.errorbar(s.paso_sobre_desvio + 0.05 * (k - 1), s.densidad, s.densidad / np.sqrt(s.pasos), fmt=marca, color=color, label=nombre,
                    **{**E.PUNTOS, "ms": 5.5})
    ax.set_yscale("log")
    ax.set_ylim(1e-5, 1)
    ax.set_xlim(-5.2, 5.2)
    ax.set_xlabel("Paso de un cuadro / desvío estándar de la partícula")
    ax.set_ylabel("Densidad de probabilidad")
    ax.legend(loc="lower center")
    E.guardar(fig, O1 + "/histograma_pasos")


def D_vs_radio():
    """Coeficiente de difusión contra radio aparente, las dos muestras. Tablas: todas_particulas.csv (cada partícula libre),
    todas_D_vs_radio_franjas.csv (promedios) y todas_D_vs_radio_ajustes.csv (la curva: «las 2 juntas», radio corrido)."""
    p, f, a = tabla(O1, "todas_particulas.csv"), tabla(O1, "todas_D_vs_radio_franjas.csv"), tabla(O1, "todas_D_vs_radio_ajustes.csv")
    c = a[(a.muestra == "las 2 juntas") & (a.curva == "radio corrido")].iloc[0]
    fig, ax = E.figura(7.0, 4.2)
    rr = np.linspace(0.62, 2.6, 300)
    ax.plot(rr, c["A [µm³/s]"] / (rr - c["p o δ [µm]"]), **E.AJUSTE, label=r"Stokes–Einstein, $D \propto 1/(R_{ap} - \delta)$")
    for muestra, color, marca in (("12/11", E.AZUL, "o"), ("19/11", E.OCRE, "D")):
        s = p[(p.muestra == muestra) & (p.motivo == "libre")]
        ax.plot(s.R_ap_um, s.D_um2_s, marca, ms=3, mfc="none", mec=color, mew=0.6, alpha=0.55, zorder=1)
        s = f[f.muestra == muestra]
        ax.errorbar(s.R_ap_um, s.D_um2_s, s.err_D_um2_s, fmt=marca, color=color, label="Muestra del %s, promedio por franja" % muestra, **E.PUNTOS)
    ax.plot([], [], "o", ms=3, mfc="none", mec=E.GRIS, mew=0.6, label="Cada partícula")
    ax.set_xlim(0.5, 2.65)
    ax.set_ylim(0, 0.45)
    ax.set_xlabel(r"Radio aparente $R_{ap}$ [µm]")
    ax.set_ylabel("Coeficiente de difusión D [µm²/s]")
    ax.legend(loc="upper right")
    E.guardar(fig, O1 + "/D_vs_radio")


# ------------------------------------------------------------------ 3 · cerca del centro: barrido de potencias
def histograma_posiciones():
    """Dónde estuvo la partícula atrapada en un escalón (LASER 5, eje x, 4.80 mW). Tabla: potencia_histograma_LASER_5_x_30mW.csv."""
    h = tabla(O3, "potencia_histograma_LASER_5_x_30mW.csv")
    fig, ax = E.figura(5.45, 3.6)
    paso = np.median(np.diff(h.x_um))
    ax.bar(h.x_um * 1000, h.cuadros, width=paso * 1000 * 0.72, color=E.AZUL, zorder=3, label="Posiciones medidas")
    ax.plot(h.x_um * 1000, h.esperado_gaussiana, **{**E.AJUSTE, "zorder": 4}, label="Gaussiana")
    ax.set_xlim(-190, 190)
    ax.set_xlabel("Posición x [nm]")
    ax.set_ylabel("Número de cuadros")
    ax.legend(loc="upper left")
    E.guardar(fig, O3 + "/histograma_posiciones")


def potencial_cerca():
    """El pozo cerca del centro a tres potencias (BARRIDO POTENCIAS 8, eje x): U = −kT ln P(x). Tabla: ocho_potencial_BARRIDO_POTENCIAS_8_x.csv."""
    p = tabla(O3, "ocho_potencial_BARRIDO_POTENCIAS_8_x.csv")
    fig, ax = E.figura(5.45, 3.6)
    for k, ((escalon, s), color, marca) in enumerate(zip(p.groupby("escalon"), E.SERIES, E.MARCAS)):
        ax.plot(s.x_um * 1000, s.U_parabola_kT, **E.AJUSTE, label="Ajuste parabólico" if k == 0 else None)
        d = s[np.isfinite(s.U_kT) & np.isfinite(s.err_U_kT)]
        ax.errorbar(d.x_um * 1000, d.U_kT, d.err_U_kT, fmt=marca, color=color, label="%.2f mW" % s.potencia_mW.iloc[0], **{**E.PUNTOS, "ms": 5})
    ax.set_xlim(-400, 400)
    ax.set_ylim(-0.2, 6)
    ax.set_xlabel("Posición x [nm]")
    ax.set_ylabel(r"Potencial U [$k_BT$]")
    h, e = ax.get_legend_handles_labels()
    fig.legend(h[1:] + h[:1], e[1:] + e[:1], loc="outside upper center", ncol=4, columnspacing=1.0, fontsize=10.5, handletextpad=0.3)
    E.guardar(fig, O3 + "/potencial_cerca")


def rigidez_potencia():
    """Rigidez contra potencia real, los ocho barridos, eje x. Tablas: ocho_escalones.csv y ocho_ajustes.csv (la recta: todo el 19/11).
    Marcador hueco: escalón que no entra en el ajuste (la partícula no está sola o en foco)."""
    e, a = tabla(O3, "ocho_escalones.csv"), tabla(O3, "ocho_ajustes.csv")
    e = e[e.eje == "x"]
    b = a[(a.eje == "x") & a.grupo.str.startswith("Todo el 19/11")].pendiente_pN_um_mW.iloc[0]
    fig, ax = E.figura(7.3, 4.2)
    ax.plot([0, 5.6], [0, 5.6 * b], **E.AJUSTE, label="Ajuste lineal por el origen (19/11)")
    grupos = (((1, 2), "Barridos 1 y 2 (12/11)"), ((3, 4, 5, 6), "Barridos 3 a 6 (19/11)"), ((7, 8), "Barridos 7 y 8 (19/11, potencia medida)"))
    for (cuales, nombre), color, marca in zip(grupos, E.SERIES, E.MARCAS):
        s = e[e.barrido.isin(cuales)]
        for limpio in (True, False):
            g = s[s.limpio == limpio]
            if len(g):
                ax.errorbar(g.potencia_mW, g.kappa_pN_um, g.err_kappa_final, g.err_potencia_mW, fmt=marca, color=color,
                            mfc=color if limpio else "white", label=nombre if limpio else None,
                            **{**E.PUNTOS, "mec": "white" if limpio else color, "mew": 0.9 if limpio else 1.3})
    ax.set_xlim(0, 5.6)
    ax.set_ylim(0, 3.1)
    ax.set_xlabel("Potencia real P [mW]")
    ax.set_ylabel(r"Rigidez $\kappa_x$ [pN/µm]")
    ax.legend(loc="upper left")
    E.guardar(fig, O3 + "/rigidez_potencia")


REAL = {30: 4.80, 15: 1.83, 7: 0.37}       # display → potencia real [mW] (calibración del 19/11)


def cociente_acumulado():
    """Cuánto más probable es la trayectoria con el pozo que sin él, sumado paso a paso (LASER 5, eje x, tres potencias).
    Tabla: verosimilitud_pasos.csv."""
    p = tabla(O3, "verosimilitud_pasos.csv")
    fig, ax = E.figura(7.3, 4.2)
    ax.axhline(0, color=E.GRIS, lw=0.8, zorder=2)
    for escalon, color in zip((1, 4, 5), E.SERIES):
        s = p[(p.grabacion == "LASER 5") & (p.escalon == escalon) & (p.eje == "x")]
        ax.plot(s.t_s - s.t_s.iloc[0] + s.dt_s.iloc[0], np.cumsum(s.ln_p_pozo - s.ln_p_libre), "-", color=color, lw=1.8, zorder=3,
                label="%.2f mW" % REAL[int(s.potencia_mW.iloc[0])])
    ax.set_xlim(0, 26)
    ax.set_ylim(-5, 190)
    ax.set_xlabel("Tiempo desde el inicio del tramo [s]")
    ax.set_ylabel(r"ln $L_{pozo}$ − ln $L_{libre}$, acumulado")
    ax.legend(loc="upper left")
    E.guardar(fig, O3 + "/cociente_acumulado")


# ------------------------------------------------------------------ 2 · lejos del centro: patadas
GRUPOS = (("BARRIDO 1", "x", "Barrido 1 (horizontal)"), ("BARRIDO STEPSIZE 2", "x", "Barrido stepsize 2 (horizontal)"),
          ("BARRIDO STEPSIZE 3", "y", "Barrido stepsize 3 (vertical)"))
K_POZO, W_POZO = 38.1, 1.14         # ajuste conjunto de BARRIDO 1 y BARRIDO STEPSIZE 2: κ/γ [1/s] y ancho [µm] («fuerza y pozo.ipynb», sección 3)


def gamma_libres():
    f = tabla(O2, "fuerza_en_pN.csv")
    return float(f[f["gamma de"].str.startswith("partículas libres")]["gamma [1e-8 N·s/m]"].iloc[0]) * 1e-8       # N·s/m


def mapa_de_fuerza():
    """Fuerza de la trampa contra la posición de la partícula, de las patadas. Tabla: pozo_mapa.csv (F/γ) × γ de las libres (fuerza_en_pN.csv)."""
    m, g = tabla(O2, "pozo_mapa.csv"), gamma_libres() * 1e6          # pN por µm/s
    fig, ax = E.figura(5.4, 3.1)
    xx = np.linspace(-0.5, 7.5, 400)
    ax.plot(xx, -g * K_POZO * xx * np.exp(-xx ** 2 / (2 * W_POZO ** 2)), **E.AJUSTE, label="Pozo gaussiano")
    for k, ((nombre, eje, etiqueta), color, marca) in enumerate(zip(GRUPOS, E.SERIES, E.MARCAS)):
        s = m[(m.grabacion == nombre) & (m.eje == eje)]
        ax.errorbar(s.xi_um + 0.03 * (k - 1), g * s.u_um_s, g * s.err_u_um_s, fmt=marca, color=color, label=etiqueta, **{**E.PUNTOS, "ms": 5.5})
    ax.set_xlim(-0.6, 7.6)
    ax.set_xlabel("Posición de la partícula ξ [µm]")
    ax.set_ylabel("Fuerza de la trampa [pN]")
    ax.legend(loc="lower right", fontsize=10)
    E.guardar(fig, O2 + "/mapa_de_fuerza")


def pozo_de_potencial():
    """El pozo en kT: la integral del mapa de fuerza medido, desde afuera hacia el centro, y el pozo gaussiano ajustado. Tabla: pozo_mapa.csv."""
    m, a = tabla(O2, "pozo_mapa.csv"), gamma_libres() * 1e-12 / KT   # kT por µm²/s
    fig, ax = E.figura(5.4, 3.1)
    xx = np.linspace(-1, 7.5, 400)
    ax.plot(xx, -a * K_POZO * W_POZO ** 2 * np.exp(-xx ** 2 / (2 * W_POZO ** 2)), **E.AJUSTE, label="Pozo gaussiano")
    for (nombre, eje, etiqueta), color, marca in zip(GRUPOS, E.SERIES, E.MARCAS):
        s = m[(m.grabacion == nombre) & (m.eje == eje) & (m.xi_um > -0.05)].sort_values("xi_um")
        x, u = s.xi_um.values, s.u_um_s.values
        U = np.r_[0, np.cumsum(0.5 * (u[1:] + u[:-1]) * np.diff(x))]
        ax.plot(x, -(U - U[-1]) * a, marca, color=color, ms=5.5, mec="white", mew=0.9, zorder=3, label=etiqueta)
    ax.set_xlim(-1.1, 7.6)
    ax.set_xlabel("Posición de la partícula ξ [µm]")
    ax.set_ylabel(r"Potencial U [$k_BT$]")
    ax.legend(loc="lower right", fontsize=10)
    E.guardar(fig, O2 + "/pozo_de_potencial")


FIGURAS = (quieta_en_el_tiempo, trayectorias_libres, msd_promedio, histograma_pasos, D_vs_radio,
           histograma_posiciones, potencial_cerca, rigidez_potencia, cociente_acumulado, mapa_de_fuerza, pozo_de_potencial)

if __name__ == "__main__":
    E.aplicar()
    pedidas = sys.argv[1:]
    for f in FIGURAS:
        if not pedidas or f.__name__ in pedidas:
            f()
