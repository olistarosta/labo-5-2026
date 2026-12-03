"""Las figuras de la presentación, rehechas desde las tablas de resultados del análisis.

No recalcula nada: lee los CSV de <objetivo>/resultados/ (y las trayectorias de datos/) y los
dibuja con el estilo de la presentación (presentación/ESTILO_FIGURAS.md, estilo_presentacion.py).
Cada función es una figura y dice arriba de qué tabla sale.
Las excepciones: las dos que explican cómo se ajusta una distribución (histograma_segun_bines y
verosimilitud_sin_bines), que ajustan a propósito, para mostrar el método con datos reales; y
msd_con_y_sin_deriva, pasos_en_x_y y pasos_segun_retardo, que calculan con las funciones del análisis lo que
no está en ninguna tabla (el MSD con y sin deriva de una grabación, los pasos sueltos).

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
def con_y_sin_deriva():
    """La misma partícula libre (la 8 de BROWNIANO 2, 60 s) como se la mide, arrastrada por el líquido, y después de
    restarle la deriva: una recta en x y otra en y. Tabla: datos/BROWNIANO 2/trayectorias.csv."""
    t = trayectorias("BROWNIANO 2")
    s = t[(t.particula == 8) & t.x_px.notna() & (t.colision == 0)].iloc[:600]
    x, y = (s.x_um - s.x_um.iloc[0]).values, -(s.y_um - s.y_um.iloc[0]).values
    rx, ry = np.polyfit(s.t_s, x, 1), np.polyfit(s.t_s, y, 1)
    fig, ax = E.figura(7.0, 4.2)
    ax.plot(np.polyval(rx, s.t_s), np.polyval(ry, s.t_s), color=E.TINTA, lw=1.4, ls=(0, (4, 3)), zorder=2, label="La deriva: una recta")
    ax.plot(x, y, "-", color=E.VIOLETA, lw=1.0, zorder=3, label="Como se mide")
    xs, ys = x - np.polyval(rx, s.t_s), y - np.polyval(ry, s.t_s)
    ax.plot(xs - xs[0], ys - ys[0], "-", color=E.TURQUESA, lw=1.0, zorder=3, label="Sin la deriva")
    ax.plot(0, 0, "o", ms=6, color=E.TINTA, mec="white", mew=1.0, zorder=5)
    ax.set_aspect("equal", adjustable="datalim")
    ax.set_xlabel("x [µm]")
    ax.set_ylabel("y [µm]")
    ax.legend(loc="best")
    print("  deriva de la particula 8: %.2f um/s" % np.hypot(rx[0], ry[0]))
    E.guardar(fig, O1 + "/con_y_sin_deriva")


def msd_con_y_sin_deriva():
    """El MSD promedio de las partículas libres de BROWNIANO 2 sin restar la deriva y con la deriva restada (una recta
    por partícula), y la recta ajustada a todos los puntos de la curva corregida, pesada por sus errores (pedido de
    Lenny; el análisis ajusta solo los primeros cuatro retardos, sin pesos, y eso se imprime para comparar). Es la
    figura msd_BROWNIANO_2 de «comparación de mediciones», con este estilo.
    No hay tabla con estos puntos: se calculan acá con las mismas funciones (codigo/trayectorias.py) y los mismos
    cortes (trayectorias de 200 cuadros o más, hasta 30 retardos, sin las confinadas)."""
    if os.path.join(PINZAS, "codigo") not in sys.path:
        sys.path.insert(0, os.path.join(PINZAS, "codigo"))
    from trayectorias import analizar_deriva, cargar, matrices, msd, pendiente_loglog
    retardos, n_ajuste = 30, 4
    datos = cargar(os.path.join(PINZAS, "datos", "BROWNIANO 2"))
    datos["tr"].loc[datos["tr"].colision == 1, ["x_px", "y_px"]] = np.nan
    t, X, Y, _, _ = matrices(datos, escala_um=UM_POR_PX)
    largas = np.isfinite(X).sum(0) >= 200
    X, Y = X[:, largas], Y[:, largas]
    recta = analizar_deriva(t, X, Y, "recta por partícula", max_lag=retardos, n_ajuste=n_ajuste)
    libres = pendiente_loglog(msd(t, recta["Xs"], recta["Ys"], retardos)) >= 0.5          # las confinadas no difunden
    a = analizar_deriva(t, X[:, libres], Y[:, libres], "sin restar", max_lag=retardos, n_ajuste=n_ajuste)
    b = analizar_deriva(t, X[:, libres], Y[:, libres], "recta por partícula", max_lag=retardos, n_ajuste=n_ajuste)
    pendiente_4 = np.polyfit(b["tau"][:n_ajuste], b["msd"][:n_ajuste], 1)[0]                # sin pesos, como en el análisis
    pendiente, ordenada = np.polyfit(b["tau"], b["msd"], 1, w=1 / b["err_msd"])              # todos los puntos, pesados
    fig, ax = E.figura(5.6, 3.08)
    tt = np.array([0, b["tau"][-1]])
    ax.plot(tt, pendiente * tt + ordenada, **E.AJUSTE, label="Ajuste lineal")
    ax.errorbar(a["tau"], a["msd"], a["err_msd"], fmt=E.MARCAS[0], color=E.VIOLETA, label="Sin restar la deriva", **E.PUNTOS)
    ax.errorbar(b["tau"], b["msd"], b["err_msd"], fmt=E.MARCAS[1], color=E.TURQUESA, label="Con la deriva restada", **{**E.PUNTOS, "zorder": 4})
    ax.set_xlabel("Retardo τ [s]")
    ax.set_ylabel("MSD [µm²]")
    ax.set_xlim(0, 3.1)
    ax.set_ylim(0, None)
    h, e = ax.get_legend_handles_labels()
    ax.legend(h[1:] + h[:1], e[1:] + e[:1], loc="upper left")
    print("  %d particulas libres; D = %.3f um2/s (pendiente/4, todos los puntos; con los 4 primeros %.3f); a 3 s: %.2f sin restar, %.2f con la deriva restada"
          % (libres.sum(), pendiente / 4, pendiente_4 / 4, a["msd"][-1], b["msd"][-1]))
    E.guardar(fig, O1 + "/msd_con_y_sin_deriva")


# Los tres tamaños de partícula, por su radio aparente (los bordes del análisis: 1.2, 1.6 y 2.1 µm). En las tablas se
# llaman nominal, intermedia y chica; en la presentación, grandes (1.6 a 2.1 µm), medianas (1.2 a 1.6 µm) y chicas (hasta
# 1.2 µm). En las figuras va solo el nombre: qué radio es cada grupo se dice una vez, en el texto de la diapositiva.
# (Las 5 de más de 2.1 µm, que el análisis llama «grande», son agregados y no entran en ninguna figura.)
CLASES = (("nominal", "Grandes"), ("intermedia", "Medianas"), ("chica", "Chicas"))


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
    ax.set_ylabel("MSD [µm²]")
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
    h, e = ax.get_legend_handles_labels()
    ax.legend(h[1:] + h[:1], e[1:] + e[:1], loc="lower center")
    E.guardar(fig, O1 + "/histograma_pasos")


# --- los pasos en x y en y, y para distintos retardos: se calculan acá (no hay tabla con los pasos sueltos)
DT_PASOS = 0.0998             # s: el paso de un cuadro en las grabaciones a 10 cuadros por segundo


def _grabaciones(solo_a_10=False):
    """Las partículas libres del 12/11, por grabación: [(grabación cargada, su tabla)]. Con solo_a_10, nada más que las
    grabaciones a 10 cuadros por segundo (así el paso de un cuadro dura lo mismo en todas)."""
    if os.path.join(PINZAS, "codigo") not in sys.path:
        sys.path.insert(0, os.path.join(PINZAS, "codigo"))
    import browniano_todas as bt
    p = tabla(O1, "todas_particulas.csv")
    p = p[(p.muestra == "12/11") & (p.motivo == "libre")]
    sal = []
    for nombre, s in p.groupby("grabacion", sort=False):
        g = bt.cargar(nombre)
        if not solo_a_10 or abs(g["dt"] - DT_PASOS) < 0.002:
            sal.append((g, s))
    return bt, sal


def _histograma(ax, datos, bordes, color, marca, etiqueta, corr=0.0):
    c, _ = np.histogram(datos, bordes)
    x, ancho = 0.5 * (bordes[1:] + bordes[:-1]), bordes[1] - bordes[0]
    ok = c > 0
    d = c / (len(datos) * ancho)
    ax.errorbar(x[ok] + corr, d[ok], d[ok] / np.sqrt(c[ok]), fmt=marca, color=color, label=etiqueta, **{**E.PUNTOS, "ms": 5})


def pasos_en_x_y():
    """Los pasos de un cuadro en x y en y de todas las partículas libres del 12/11 (los tres tamaños juntos), cada paso
    dividido por el desvío de su partícula (uno solo para los dos ejes: la raíz del promedio de las dos varianzas), con
    la gaussiana de ancho 1. Si la partícula difundiera distinto en x que en y, una campana saldría más ancha que la otra.
    Va al lado de histograma_pasos (los mismos pasos, por tamaño): mismo tamaño y mismos ejes. Los colores no son los
    de las series: en esa figura el azul y el ocre son tamaños, y acá x e y no tienen que parecer un tamaño."""
    bt, grabaciones = _grabaciones()
    zx, zy, cuantas = [], [], 0
    for g, s in grabaciones:
        for uno in bt.pasos(g, s.particula.values):
            if len(uno["dx"]) >= 50 and len(uno["dy"]) >= 50:
                sd = np.sqrt(0.5 * (uno["dx"].var() + uno["dy"].var()))
                zx.append(uno["dx"] / sd), zy.append(uno["dy"] / sd)
                cuantas += 1
    zx, zy = np.concatenate(zx), np.concatenate(zy)
    fig, ax = E.figura(7.3, 4.2)
    zz = np.linspace(-5, 5, 300)
    ax.plot(zz, np.exp(-zz ** 2 / 2) / np.sqrt(2 * np.pi), **E.AJUSTE, label="Gaussiana")
    bordes = np.arange(-5, 5.01, 0.25)
    for d, color, marca, etiqueta, corr in ((zx, E.VIOLETA, "o", "Pasos en x", -0.03), (zy, E.TURQUESA, "D", "Pasos en y", 0.03)):
        _histograma(ax, d, bordes, color, marca, etiqueta, corr=corr)
    ax.set_yscale("log")
    ax.set_ylim(1e-5, 1)
    ax.set_xlim(-5.2, 5.2)
    ax.set_xlabel("Paso de un cuadro / desvío estándar de la partícula")
    ax.set_ylabel("Densidad de probabilidad")
    h, e = ax.get_legend_handles_labels()
    ax.legend(h[1:] + h[:1], e[1:] + e[:1], loc="lower center")
    print("  %d particulas, %d pasos por eje; desvio de los pasos normalizados: %.3f en x, %.3f en y" % (cuantas, len(zx), zx.std(), zy.std()))
    E.guardar(fig, O1 + "/pasos_en_x_y")


RETARDOS = (1, 4, 16)         # cuadros: 0.1, 0.4 y 1.6 s


def pasos_segun_retardo():
    """Cuánto se movió una partícula grande (la clase «nominal» de las tablas) en 0.1, 0.4 y 1.6 s (en x y en y), con la gaussiana del mismo desvío: con
    pasos más largos la campana se ensancha y se achata, σ² = 2Dτ. Solo las grabaciones a 10 cuadros por segundo; a cada
    partícula se le resta su deriva (una recta) en cada tramo con la platina quieta."""
    _, grabaciones = _grabaciones(solo_a_10=True)
    juntos = {n: [] for n in RETARDOS}
    for g, s in grabaciones:
        col = {int(p): k for k, p in enumerate(g["ids"])}
        t = np.arange(g["n"]) * g["dt"]
        for p in s[s.clase == "nominal"].particula.values:
            for v in (g["X"][:, col[int(p)]], g["Y"][:, col[int(p)]]):
                for tramo in np.unique(g["tramo"][g["tramo"] >= 0]):
                    ok = (g["tramo"] == tramo) & np.isfinite(v)
                    if ok.sum() < 100:
                        continue
                    w = np.where(g["tramo"] == tramo, v, np.nan) - np.polyval(np.polyfit(t[ok], v[ok], 1), t)
                    for n in RETARDOS:
                        d = w[n:] - w[:-n]
                        juntos[n].append(d[np.isfinite(d)])
    fig, ax = E.figura(7.0, 4.2)
    xx = np.linspace(-1.6, 1.6, 500)
    for k, (n, color, marca) in enumerate(zip(RETARDOS, E.SERIES, E.MARCAS)):
        d = np.concatenate(juntos[n])
        sd = d.std()
        ax.plot(xx, np.exp(-xx ** 2 / (2 * sd ** 2)) / np.sqrt(2 * np.pi * sd ** 2), **E.AJUSTE, label="Gaussiana del mismo desvío" if k == 0 else None)
        _histograma(ax, d, np.arange(-1.6, 1.601, 0.05), color, marca, "Δt = %.1f s" % (n * DT_PASOS))
        print("  retardo %4.1f s: %6d desplazamientos, desvio %.3f um; raiz(2 D tau) con D = 0.076: %.3f um" % (n * DT_PASOS, len(d), sd, np.sqrt(2 * 0.076 * n * DT_PASOS)))
    ax.set_xlim(-1.5, 1.5)
    ax.set_ylim(0, None)
    ax.set_xlabel("Desplazamiento Δx en un tiempo Δt [µm]")
    ax.set_ylabel("Densidad de probabilidad [1/µm]")
    h, e = ax.get_legend_handles_labels()
    ax.legend(h[1:] + h[:1], e[1:] + e[:1], loc="upper right")
    E.guardar(fig, O1 + "/pasos_segun_retardo")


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


def viscosidad_stokes_einstein():
    """Stokes–Einstein puesto como una recta: 1/D contra el radio aparente, muestra del 12/11. Por la difracción las
    partículas se ven más grandes de lo que son: el radio real es R_ap − δ. Con D = k_BT / (6πη (R_ap − δ)) queda
    1/D = (6πη / k_BT) (R_ap − δ): la pendiente da la viscosidad y el corte con el eje, δ.
    Los puntos chicos son las partículas libres una por una (todas_particulas.csv); los grandes, el promedio de cada
    tamaño (D medio y radio aparente medio, con el error del promedio). La recta se ajusta acá a esos tres promedios:
    partícula por partícula no conviene, porque el radio de cada una baila 0.2 µm con el foco y eso aplasta la recta.
    No entran las cuatro de más de 2.1 µm, como en msd_promedio."""
    from scipy import optimize
    p = tabla(O1, "todas_particulas.csv")
    p = p[(p.muestra == "12/11") & (p.motivo == "libre")]
    fig, ax = E.figura(6.2, 4.2)
    R, D, eD = [], [], []
    for (clase, nombre), color, marca in zip(CLASES, E.SERIES, E.MARCAS):
        s = p[p.clase == clase]
        ax.plot(s.R_ap_um, 1 / s.D_um2_s, marca, ms=3, mfc="none", mec=color, mew=0.6, alpha=0.45, zorder=1)
        R.append(s.R_ap_um.mean()), D.append(s.D_um2_s.mean()), eD.append(s.D_um2_s.std() / np.sqrt(len(s)))
        ax.errorbar(R[-1], 1 / D[-1], eD[-1] / D[-1] ** 2, fmt=marca, color=color, label=nombre, **{**E.PUNTOS, "ms": 9.5, "mew": 1.5, "zorder": 4})
    (A, delta), cov = optimize.curve_fit(lambda r, A, d: A / (r - d), R, D, p0=[0.1, 0.4], sigma=eD, absolute_sigma=True)
    rr = np.array([delta, 2.3])
    ax.plot(rr, (rr - delta) / A, **E.AJUSTE, label="Ajuste: Stokes–Einstein")
    # el corrimiento δ, marcado sobre el eje: de cero a donde la recta lo corta
    ax.annotate("", xy=(delta, 1.3), xytext=(0, 1.3), arrowprops=dict(arrowstyle="<->", color=E.TINTA, lw=1.2, shrinkA=0, shrinkB=0), zorder=5)
    ax.text(delta / 2, 1.8, "δ", ha="center", va="bottom", color=E.TINTA, fontsize=13)
    techo = 27
    ax.set_xlim(0, 2.3)
    ax.set_ylim(0, techo)
    ax.set_xlabel(r"Radio aparente $R_{ap}$ [µm]")
    ax.set_ylabel("1/D [s/µm²]")
    h, e = ax.get_legend_handles_labels()
    ax.legend(h[1:] + h[:1], e[1:] + e[:1], loc="upper left")
    eta = 1e3 * 1.380649e-23 * 296.15 / (6 * np.pi * A * 1e-18)                 # mPa·s, a 23 °C
    chi2 = float(np.sum(((np.array(D) - A / (np.array(R) - delta)) / np.array(eD)) ** 2))
    print("  viscosidad %.2f +- %.2f mPa.s; delta %.2f +- %.2f um; chi2 %.1f con 1 grado de libertad; %d particulas fuera del grafico (1/D > %d)"
          % (eta, eta * np.sqrt(cov[0, 0]) / A, delta, np.sqrt(cov[1, 1]), chi2, int((1 / p[p.clase.isin([c for c, _ in CLASES])].D_um2_s > techo).sum()), techo))
    E.guardar(fig, O1 + "/viscosidad_stokes_einstein")


# ------------------------------------------------------------------ teoría: libre y atrapada
def msd_libre_y_atrapada():
    """TEORÍA, no datos: el desplazamiento cuadrático medio en x de una partícula libre (2 D τ) y de una atrapada
    (satura en 2 kT/κ después de τ_c = γ/κ), con los valores medidos: D de las nominales (todas_D_por_clase.csv)
    y κ y γ de las patadas (fuerza_en_pN.csv)."""
    d, f = tabla(O1, "todas_D_por_clase.csv"), tabla(O2, "fuerza_en_pN.csv")
    D = float(d[(d.muestra == "12/11") & (d.clase == "nominal")]["D [µm²/s]"].iloc[0])
    f = f[f["gamma de"].str.startswith("partículas libres")].iloc[0]
    kappa, gamma = float(f["rigidez kappa [pN/µm]"]) * 1e-6, float(f["gamma [1e-8 N·s/m]"]) * 1e-8        # N/m, N·s/m
    tau_c, meseta = gamma / kappa, 2 * KT / kappa * 1e12                                                   # s, µm²
    tau = np.logspace(-3, 1, 400)
    fig, ax = E.figura(7.0, 4.2)
    ax.plot(tau, 2 * D * tau, color=E.AZUL, lw=2.0, zorder=3, label="Libre")
    ax.plot(tau, meseta * (1 - np.exp(-tau / tau_c)), color=E.ROJO, lw=2.0, zorder=3, label="Atrapada")
    ax.axvline(tau_c, color=E.GRIS, lw=0.9, ls=(0, (4, 3)), zorder=2)
    ax.text(tau_c * 1.15, 2.2e-6, r"$\tau_c = \gamma/\kappa$", fontsize=10.5, va="bottom")
    ax.text(9, meseta * 1.25, r"$2\,k_BT/\kappa$", fontsize=10.5, ha="right", va="bottom")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(1e-3, 10)
    ax.set_ylim(1.5e-6, 5)
    ax.set_xlabel("Retardo τ [s]")
    ax.set_ylabel(r"Desplazamiento cuadrático medio en x [µm²]")
    ax.legend(loc="upper left")
    print("  D = %.3f um2/s, kappa = %.2f pN/um, tau_c = %.0f ms, meseta = %.4f um2 (sigma = %.0f nm)" % (D, kappa * 1e6, tau_c * 1e3, meseta, 1e3 * np.sqrt(meseta / 2)))
    E.guardar(fig, O3 + "/msd_libre_y_atrapada")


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
    fig.legend(h[1:] + h[:1], e[1:] + e[:1], loc="outside upper center", ncol=4, columnspacing=0.9, fontsize=9.5, handletextpad=0.3)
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


def posiciones_atrapada():
    """Las posiciones x [nm] de la partícula atrapada en un escalón de 30 s (LASER 5, 4.80 mW), ya sin deriva.
    Tabla: verosimilitud_pasos.csv (columna x_ini_um)."""
    p = tabla(O3, "verosimilitud_pasos.csv")
    p = p[(p.grabacion == "LASER 5") & (p.escalon == 1) & (p.eje == "x")]
    return p.x_ini_um.to_numpy() * 1000.0


def campana(x, mu, s):
    return np.exp(-(x - mu) ** 2 / (2 * s ** 2)) / (s * np.sqrt(2 * np.pi))


BINES = (50.0, 8.0)             # nm: los dos anchos de bin que se comparan
TAM_AJUSTE = (5.37, 1.85)       # pulgadas: las dos figuras van una al lado de la otra, del mismo tamaño
ABAJO, ALTO = 0.28, 0.675       # los ejes en posiciones fijas (no automáticas), para que queden alineados entre las dos


def histograma_segun_bines():
    """Opción 1 de «¿Cómo ajustamos una distribución?»: las mismas posiciones en bines de 50 nm y en bines de 8 nm, cada
    histograma con su gaussiana ajustada por cuadrados mínimos (error raíz de n en cada bin, sin los bines vacíos).
    El ancho que sale cambia con los bines. Imprime los dos resultados, que van en el texto de la diapositiva."""
    from scipy.optimize import curve_fit
    x = posiciones_atrapada()
    N = len(x)
    fig = E.plt.figure(figsize=TAM_AJUSTE)
    xx = np.linspace(-190, 190, 400)
    for izquierda, ancho in zip((0.13, 0.64), BINES):
        ax = fig.add_axes((izquierda, ABAJO, 0.345, ALTO))
        bordes = np.arange(-200, 200 + ancho / 2, ancho)
        c, _ = np.histogram(x, bordes)
        centros = (bordes[:-1] + bordes[1:]) / 2
        ok = c > 0
        modelo = lambda v, mu, sg: N * ancho * campana(v, mu, sg)   # noqa: E731
        (mu, sg), cov = curve_fit(modelo, centros[ok], c[ok], p0=(0, 50), sigma=np.sqrt(c[ok]), absolute_sigma=True)
        ax.bar(centros, c, width=ancho * 0.72, color=E.AZUL, zorder=3)
        ax.plot(xx, modelo(xx, mu, sg), **{**E.AJUSTE, "zorder": 4})
        ax.text(0.05, 0.92, "Bines de %g nm" % ancho, transform=ax.transAxes, fontsize=10.5, va="top")
        ax.set_xlim(-190, 190)
        ax.set_xticks((-100, 0, 100))
        ax.set_ylim(0, modelo(mu, mu, sg) * 1.5)   # aire arriba para el rótulo
        ax.set_xlabel("Posición x [nm]")
        if ancho == BINES[0]:
            ax.set_ylabel("Cuentas")
            ax.yaxis.set_label_coords(-0.215, 0.5)
        print("  bines de %g nm: sigma = %.1f +- %.1f nm (N = %d, bines con menos de 5 cuentas: %d)" % (ancho, abs(sg), np.sqrt(cov[1, 1]), N, ((c > 0) & (c < 5)).sum()))
    E.guardar(fig, O3 + "/histograma_segun_bines")


def verosimilitud_sin_bines():
    """Opción 2: un solo gráfico, sin bines. Abajo, cada posición medida (una raya por posición). Arriba, la gaussiana
    de máxima verosimilitud: μ el promedio de las posiciones y σ su desvío estándar."""
    x = posiciones_atrapada()
    N = len(x)
    mu, sg = x.mean(), x.std()
    fig = E.plt.figure(figsize=TAM_AJUSTE)
    ax = fig.add_axes((0.13, ABAJO, 0.855, ALTO))
    xx = np.linspace(-190, 190, 600)
    ax.plot(xx, campana(xx, mu, sg) * 1000, **{**E.AJUSTE, "lw": 2.0, "zorder": 4})
    ax.vlines(x, -1.75, -0.55, color=E.AZUL, lw=0.55, alpha=0.6, zorder=3)
    ax.text(-182, 9.4, "Abajo: cada\nposición medida", fontsize=10.5, ha="left", va="center", linespacing=1.15)
    ax.set_xlim(-190, 190)
    ax.set_xticks((-100, 0, 100))
    ax.set_ylim(-2.3, 11.6)
    ax.set_yticks((0, 5, 10))
    ax.set_xlabel("Posición x [nm]")
    ax.set_ylabel(r"P [$10^{-3}$/nm]")
    ax.yaxis.set_label_coords(-0.072, 0.5)
    print("  maxima verosimilitud: sigma = %.1f +- %.1f nm (curvatura), N = %d" % (sg, sg / np.sqrt(2 * N), N))
    E.guardar(fig, O3 + "/verosimilitud_sin_bines")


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
# la partícula de BARRIDO STEPSIZE 2 y 3 es la misma: x en violeta e y en turquesa, como en toda la presentación; la otra, en ocre
GRUPOS = (("BARRIDO 1", "x", E.OCRE, "o"), ("BARRIDO STEPSIZE 2", "x", E.VIOLETA, "o"), ("BARRIDO STEPSIZE 3", "y", E.TURQUESA, "D"))
DIRECCION = {"x": "x", "y": "y"}          # el eje en que se dieron las patadas
# BARRIDO STEPSIZE 2 y 3 son la misma partícula (dato de Lenny, 2/12): un solo radio, medido con las dos grabaciones
MISMA_PARTICULA = {"BARRIDO 1": ("BARRIDO 1",), "BARRIDO STEPSIZE 2": ("BARRIDO STEPSIZE 2", "BARRIDO STEPSIZE 3"),
                   "BARRIDO STEPSIZE 3": ("BARRIDO STEPSIZE 2", "BARRIDO STEPSIZE 3")}
TRAMOS = "misma_cantidad"           # de las cinco formas de cortar en tramos del análisis, la de igual cantidad de intervalos por tramo
K_POZO, W_POZO = 36.0, 1.18         # ajuste conjunto de BARRIDO 1 y BARRIDO STEPSIZE 2: κ/γ [1/s] y ancho [µm] («fuerza y pozo.ipynb», sección 3)


def etiqueta_patadas(nombre, eje):
    """Cómo se nombra cada serie en la leyenda: el radio aparente de su partícula (el nombre de la grabación no dice
    nada) y el eje de las patadas."""
    if os.path.join(PINZAS, "codigo") not in sys.path:
        sys.path.insert(0, os.path.join(PINZAS, "codigo"))
    from pinzas_fuerza import radio_aparente_atrapada
    radio, desvio, tramos = radio_aparente_atrapada(MISMA_PARTICULA[nombre])
    print("  %s: radio aparente %.2f um (desvio entre %d tramos: %.2f um)" % (nombre, radio, tramos, desvio))
    return r"$R_{ap}$ = %.2f µm (%s)" % (radio, DIRECCION[eje])


def gamma_libres():
    f = tabla(O2, "fuerza_en_pN.csv")
    return float(f[f["gamma de"].str.startswith("partículas libres")]["gamma [1e-8 N·s/m]"].iloc[0]) * 1e-8       # N·s/m


def mapa_de_fuerza():
    """Fuerza de la trampa contra la posición de la partícula, de las patadas.
    Tabla: pozo_mapa_misma_cantidad.csv (F/γ) × γ de las partículas libres (fuerza_en_pN.csv)."""
    m, g = tabla(O2, "pozo_mapa_%s.csv" % TRAMOS), gamma_libres() * 1e6          # pN por µm/s
    fig, ax = E.figura(5.4, 3.1)
    xx = np.linspace(-0.5, 9, 400)
    ax.plot(xx, -g * K_POZO * xx * np.exp(-xx ** 2 / (2 * W_POZO ** 2)), **E.AJUSTE, label="Pozo gaussiano")
    for nombre, eje, color, marca in GRUPOS:
        s = m[(m.grabacion == nombre) & (m.eje == eje)]
        ax.errorbar(s.xi_um, g * s.u_um_s, g * s.err_u_um_s, fmt=marca, color=color, label=etiqueta_patadas(nombre, eje), **{**E.PUNTOS, "ms": 5})
    ax.set_xlim(-0.6, 9)
    ax.set_xlabel("Posición de la partícula ξ [µm]")
    ax.set_ylabel("Fuerza de la trampa [pN]")
    ax.legend(loc="lower right", fontsize=9)
    E.guardar(fig, O2 + "/mapa_de_fuerza")


def pozo_de_potencial():
    """El pozo en kT: la integral del mapa de fuerza medido, desde afuera hacia el centro, y el pozo gaussiano ajustado.
    Tabla: pozo_potencial_misma_cantidad.csv (U_kT y su error, sin el de γ, que es una escala común)."""
    m, a = tabla(O2, "pozo_potencial_%s.csv" % TRAMOS), gamma_libres() * 1e-12 / KT   # kT por µm²/s
    fig, ax = E.figura(5.4, 3.1)
    xx = np.linspace(-1, 9, 400)
    ax.plot(xx, -a * K_POZO * W_POZO ** 2 * np.exp(-xx ** 2 / (2 * W_POZO ** 2)), **E.AJUSTE, label="Pozo gaussiano")
    for nombre, eje, color, marca in GRUPOS:
        s = m[(m.grabacion == nombre) & (m.eje == eje)]
        ax.errorbar(s.xi_um, s.U_kT, s.err_U_kT, fmt=marca, color=color, label=etiqueta_patadas(nombre, eje), **{**E.PUNTOS, "ms": 5})
    ax.set_xlim(-1.1, 9)
    ax.set_xlabel("Posición de la partícula ξ [µm]")
    ax.set_ylabel(r"Potencial U [$k_BT$]")
    ax.legend(loc="lower right", fontsize=9)
    E.guardar(fig, O2 + "/pozo_de_potencial")


FIGURAS = (quieta_en_el_tiempo, con_y_sin_deriva, msd_con_y_sin_deriva, msd_promedio, histograma_pasos, pasos_en_x_y, pasos_segun_retardo, D_vs_radio, viscosidad_stokes_einstein, msd_libre_y_atrapada,
           histograma_posiciones, potencial_cerca, rigidez_potencia, histograma_segun_bines, verosimilitud_sin_bines, cociente_acumulado, mapa_de_fuerza, pozo_de_potencial)

if __name__ == "__main__":
    pedidas = sys.argv[1:]
    propias = {f.__name__ for f in FIGURAS}
    del_deck = [n for n in pedidas if n not in propias]
    if del_deck:                  # las hechas a la medida del deck de Drive están en figuras_del_deck.py (otra letra, otra carpeta)
        import figuras_del_deck
        figuras_del_deck.hacer(del_deck)
    if not pedidas or len(del_deck) < len(pedidas):
        E.aplicar()
        for f in FIGURAS:
            if not pedidas or f.__name__ in pedidas:
                f()
