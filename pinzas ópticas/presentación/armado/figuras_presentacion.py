"""Las figuras de la presentación de pinzas ópticas, con el estilo de presentación/ESTILO_FIGURAS.md.

Una función por figura, leyendo las tablas de <objetivo>/resultados/. Se guardan en pinzas ópticas/figuras/
(.svg, el que se sube al repositorio, y .png a 300 dpi con fondo transparente).

    python "pinzas ópticas/presentación/armado/figuras_presentacion.py"            # todas
    python "pinzas ópticas/presentación/armado/figuras_presentacion.py" pozo_de_potencial_patadas

Decisiones que la guía no cubre:
- En estas cuatro figuras cada ajuste va del color de sus datos (no en tinta): hay un ajuste por serie.
  En la leyenda, cada entrada es la serie con su curva.
- En las de patadas el marcador dice la dirección de las patadas (círculo: horizontal, cuadrado: vertical)
  y el color, la grabación.
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
PINZAS = os.path.abspath(os.path.join(AQUI, "..", ".."))                       # pinzas ópticas/
sys.path.insert(0, os.path.join(PINZAS, "codigo"))

import numpy as np
import pandas as pd
from matplotlib.legend_handler import HandlerTuple

import estilo_presentacion as E

E.SALIDA = os.path.join(PINZAS, "figuras")
POTENCIA = os.path.join(PINZAS, "3 - potencial con barrido de potencias", "resultados")
PATADAS = os.path.join(PINZAS, "2 - potencial con patadas", "resultados")
T = 296.15                                                                      # K: 23 °C, el mismo supuesto que el análisis


def leyenda_con_curvas(ax, pares, etiquetas, **kw):
    """Cada entrada: el marcador de la serie sobre su curva de ajuste."""
    ax.legend([tuple(p) for p in pares], etiquetas, handler_map={tuple: HandlerTuple(ndivide=1)}, **kw)


# ------------------------------------------------------------------------- objetivo 3: barrido de potencias
# BARRIDO POTENCIAS 8 (19/11): potencia medida con el medidor, exposición anotada (30.5 ms). Eje x, tres escalones.
G_P, EJE_P = "BARRIDO POTENCIAS 8", "x"
ESCALONES_P = (1, 4, 5)                                                         # 4.85, 2.31 y 1.56 mW


def potencial_barrido_potencias():
    """U(x) = −kT ln P(x) de cada escalón, con su parábola. Lo mismo que
    3 - potencial con barrido de potencias/figuras/ocho barridos/potencial_BARRIDO_POTENCIAS_8_x.svg."""
    d = pd.read_csv(os.path.join(POTENCIA, "ocho_potencial_%s_%s.csv" % (G_P.replace(" ", "_"), EJE_P)))
    fig, ax = E.figura(7.3, 4.2)
    pares, etiquetas = [], []
    for n, color, marca in zip(ESCALONES_P, E.SERIES, E.MARCAS):
        s = d[d.escalon == n]
        ok = np.isfinite(s.U_kT) & (s.err_U_kT < 0.75)                          # el mismo corte que la figura original
        curva, = ax.plot(s.x_um, s.U_parabola_kT, **{**E.AJUSTE, "color": color})
        puntos = ax.errorbar(s.x_um[ok], s.U_kT[ok], s.err_U_kT[ok], fmt=marca, color=color, **E.PUNTOS)
        pares.append((curva, puntos))
        etiquetas.append("%.2f mW" % s.potencia_mW.iloc[0])
    ax.set_xlabel(r"Posición $x$ [µm]")
    ax.set_ylabel(r"Potencial $U$ [$k_BT$]")
    ax.set_xlim(-0.45, 0.45)
    ax.set_ylim(-0.3, 6)
    leyenda_con_curvas(ax, pares, etiquetas, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3)   # adentro tapa las curvas
    E.guardar(fig, "potencial_barrido_potencias")


def pasos_barrido_potencias():
    """Distribución de los pasos entre cuadros consecutivos, Δx = x(n+1) − x(n), en cada escalón, con la normal que
    predice el ajuste de máxima verosimilitud de la serie (codigo/verosimilitud.py, ajustar_mv): Ornstein–Uhlenbeck
    promediado durante la exposición W más ruido de localización s², con κ y τ_c libres. En ese modelo el paso es
    normal de media 0 y varianza 2 [v S(W/τ_c) + s² − v B(W/τ_c) exp(−Δt/τ_c)], v = kT/κ."""
    import potencia as po
    import verosimilitud as vs
    from pinzas.fisica import factor_blur_covarianza as B, factor_blur_varianza as S

    cu, ru = po.tabla_cuadros(grabaciones=po.NUEVOS, sufijo="_19-11")
    esc = pd.read_csv(os.path.join(POTENCIA, "ocho_escalones.csv"))
    kT = po.KT_PN_UM(T)
    s2 = po.ruido_de_referencia(ru, G_P, EJE_P)
    W = po.EXPOSICION_S[G_P]
    ancho = 0.025                                                               # µm
    bordes = np.arange(-0.4, 0.4 + ancho / 2, ancho)
    centros = 0.5 * (bordes[1:] + bordes[:-1])
    xx = np.linspace(-0.4, 0.4, 400)

    fig, ax = E.figura(7.3, 4.2)
    pares, etiquetas, filas = [], [], []
    for k, (n, color, marca) in enumerate(zip(ESCALONES_P, E.SERIES, E.MARCAS)):
        e = esc[(esc.grabacion == G_P) & (esc.escalon == n) & (esc.eje == EJE_P)].iloc[0]
        d = cu[(cu.grabacion == G_P) & (cu.t_s >= e.t_ini_usado_s) & (cu.t_s < e.t_fin_usado_s)]
        t, x = d.t_s.values, d["%sc_um" % EJE_P].values
        t, x = t[np.isfinite(x)], x[np.isfinite(x)]
        dt = float(np.median(np.diff(t)))
        seguidos = np.abs(np.diff(t) - dt) < 0.3 * dt                           # solo pasos entre cuadros consecutivos
        paso = np.diff(x)[seguidos]

        a = vs.ajustar_mv(t, x, W, s2, kT)
        v, tau = kT / a["kappa"], a["tau_c_s"]
        var = 2 * (v * float(S(W / tau)) + s2 - v * float(B(W / tau)) * np.exp(-dt / tau))

        h, _ = np.histogram(paso, bordes)
        dens, err = h / (len(paso) * ancho), np.sqrt(h) / (len(paso) * ancho)
        hay = h > 0
        curva, = ax.plot(xx, np.exp(-xx ** 2 / (2 * var)) / np.sqrt(2 * np.pi * var), **{**E.AJUSTE, "color": color})
        puntos = ax.errorbar(centros[hay] + 0.003 * (k - 1), dens[hay], err[hay], fmt=marca, color=color, **E.PUNTOS)
        pares.append((curva, puntos))
        etiquetas.append("%.2f mW" % e.potencia_mW)
        filas.append(dict(grabacion=G_P, escalon=n, potencia_mW=e.potencia_mW, eje=EJE_P, pasos=len(paso), dt_s=dt, W_s=W,
                          ruido_um2=s2, kappa_pN_um=a["kappa"], err_kappa=a["err_kappa"], tau_c_s=tau, err_tau_c_s=a["err_tau_c_s"],
                          gamma_1e8=a["gamma"] * 100, err_gamma_1e8=a["err_gamma"] * 100, desvio_pasos_medido_um=paso.std(ddof=1),
                          desvio_pasos_ajuste_um=np.sqrt(var), kappa_equiparticion=e.kappa_pN_um))
    ax.set_xlabel(r"Paso entre cuadros $\Delta x$ [µm]")
    ax.set_ylabel("Densidad de probabilidad [1/µm]")
    ax.set_xlim(-0.4, 0.4)
    ax.set_ylim(0, None)
    leyenda_con_curvas(ax, pares, etiquetas, loc="upper right")
    E.guardar(fig, "pasos_barrido_potencias")
    tabla = pd.DataFrame(filas)
    tabla.to_csv(os.path.join(POTENCIA, "presentacion_pasos_%s_%s.csv" % (G_P.replace(" ", "_"), EJE_P)), index=False,
                 float_format="%.5g")
    print(tabla[["potencia_mW", "pasos", "kappa_pN_um", "err_kappa", "tau_c_s", "err_tau_c_s", "gamma_1e8", "err_gamma_1e8",
                 "desvio_pasos_medido_um", "desvio_pasos_ajuste_um", "kappa_equiparticion"]].round(4).to_string(index=False))


def _recta_por_el_origen(x, y, ex, ey, vueltas=20):
    """y = b·x con error en los dos ejes: el error de x se pasa a y con la pendiente y se repite hasta que b no cambia
    (lo mismo que recta_por_el_origen en «los ocho barridos con la potencia calibrada»). Devuelve b, error, chi2, gl."""
    x, y, ex, ey = (np.asarray(v, float) for v in (x, y, ex, ey))
    b = np.sum(x * y) / np.sum(x * x)
    for _ in range(vueltas):
        w = 1 / (ey ** 2 + (b * ex) ** 2)
        b = np.sum(w * x * y) / np.sum(w * x * x)
    return b, 1 / np.sqrt(np.sum(w * x * x)), float(np.sum(w * (y - b * x) ** 2)), len(x) - 1


def rigidez_potencia_barrido_8():
    """Rigidez contra la potencia real en el barrido 8 (potencia medida con el medidor, los cinco escalones buenos
    en los dos ejes): x e y, cada uno con su ajuste lineal por el origen, del color de sus datos."""
    esc = pd.read_csv(os.path.join(POTENCIA, "ocho_escalones.csv"))
    fig, ax = E.figura(7.3, 4.2)
    pp = np.array([0, 5.4])
    pares, etiquetas = [], []
    for k, (eje, color, marca) in enumerate((("x", E.AZUL, "o"), ("y", E.OCRE, "D"))):
        s = esc[(esc.grabacion == "BARRIDO POTENCIAS 8") & (esc.eje == eje) & esc.limpio]
        b, eb, chi2, gl = _recta_por_el_origen(s.potencia_mW, s.kappa_pN_um, s.err_potencia_mW, s.err_kappa_final)
        print("barrido 8, %s: pendiente %.3f ± %.3f pN/µm por mW, chi2 = %.1f / %d" % (eje, b, eb, chi2, gl))
        curva, = ax.plot(pp, b * pp, **{**E.AJUSTE, "color": color})
        puntos = ax.errorbar(s.potencia_mW + 0.03 * (2 * k - 1), s.kappa_pN_um, s.err_kappa_final, s.err_potencia_mW,
                             fmt=marca, color=color, **E.PUNTOS)
        pares.append((curva, puntos))
        etiquetas.append("Eje %s" % eje)
    ax.set_xlabel(r"Potencia real $P$ [mW]")
    ax.set_ylabel(r"Rigidez $\kappa$ [pN/µm]")
    ax.set_xlim(0, 5.4)
    ax.set_ylim(0, 1.8)
    leyenda_con_curvas(ax, pares, etiquetas, loc="upper left")
    E.guardar(fig, "rigidez_potencia_barrido_8")


# ------------------------------------------------------------------------- objetivo 2: potencial con patadas
# versión «misma cantidad» de los tramos (4 intervalos por tramo, ancho mínimo 0.15 µm), y su ajuste directo a los
# tramos sin ponderar (ajustar_tramos en «fuerza y pozo.ipynb»; en las figuras viejas, la curva punteada)
GRUPOS = (("BARRIDO 1", "x", E.AZUL, "Barrido 1 (horizontal)"),
          ("BARRIDO STEPSIZE 2", "x", E.OCRE, "Barrido stepsize 2 (horizontal)"),
          ("BARRIDO STEPSIZE 3", "y", E.VERDE, "Barrido stepsize 3 (vertical)"))
MARCA_EJE = {"x": "o", "y": "s"}
KB = 1.380649e-23


def _ajuste_tramos(g):
    from scipy.optimize import curve_fit
    from pinzas_fuerza import fuerza_modelo
    (k, w), cov = curve_fit(fuerza_modelo, g.xi_um.values, g.u_um_s.values, p0=[35.0, 1.2])
    return k, w, np.sqrt(np.diag(cov))


def _serie(tabla, nombre, eje):
    return tabla[(tabla.grabacion == nombre) & (tabla.eje == eje)].sort_values("xi_um")


def mapa_de_fuerza_patadas():
    """F/γ en cada tramo de ξ, con el ajuste gaussiano a los tramos."""
    from pinzas_fuerza import fuerza_modelo
    m = pd.read_csv(os.path.join(PATADAS, "pozo_mapa_misma_cantidad.csv"))
    xx = np.linspace(-0.6, 9.0, 500)
    fig, ax = E.figura(7.3, 4.2)
    pares, etiquetas = [], []
    for nombre, eje, color, etiqueta in GRUPOS:
        g = _serie(m, nombre, eje)
        k, w, err = _ajuste_tramos(g)
        print("%-19s (%s): k = %.1f ± %.1f 1/s, w = %.2f ± %.2f µm" % (nombre, eje, k, err[0], w, err[1]))
        curva, = ax.plot(xx, fuerza_modelo(xx, k, w), **{**E.AJUSTE, "color": color})
        puntos = ax.errorbar(g.xi_um, g.u_um_s, g.err_u_um_s, fmt=MARCA_EJE[eje], color=color, **E.PUNTOS)
        pares.append((curva, puntos))
        etiquetas.append(etiqueta)
    ax.set_xlabel(r"Posición de la partícula $\xi$ [µm]")
    ax.set_ylabel(r"$F_\mathrm{trampa}/\gamma$ [µm/s]")
    ax.set_xlim(-0.6, 9.0)
    leyenda_con_curvas(ax, pares, etiquetas, loc="lower right")
    E.guardar(fig, "mapa_de_fuerza_patadas")


def pozo_de_potencial_patadas():
    """U(ξ) en kT: la integral de los tramos, con la integral exacta del ajuste gaussiano a los tramos,
    U = −γ k w² exp(−ξ²/2w²), con el γ de las partículas libres (el mismo que pasa los puntos a kT)."""
    p = pd.read_csv(os.path.join(PATADAS, "pozo_potencial_misma_cantidad.csv"))
    m = pd.read_csv(os.path.join(PATADAS, "pozo_mapa_misma_cantidad.csv"))
    f = pd.read_csv(os.path.join(PATADAS, "fuerza_en_pN.csv"))
    gamma = f.loc[f["gamma de"] == "partículas libres (central)", "gamma [1e-8 N·s/m]"].iloc[0] * 1e-8
    esc = gamma * 1e-12 / (KB * T)                                              # (µm/s)·µm → kT
    xx = np.linspace(-1.0, 9.0, 500)
    fig, ax = E.figura(7.3, 4.2)
    pares, etiquetas = [], []
    for nombre, eje, color, etiqueta in GRUPOS:
        g = _serie(p, nombre, eje)
        k, w, _ = _ajuste_tramos(_serie(m, nombre, eje))
        print("%-19s (%s): profundidad del ajuste a los tramos %.0f kT; puntos en el centro %.0f ± %.0f kT"
              % (nombre, eje, k * w ** 2 * esc, g.U_kT.iloc[0], g.err_U_kT.iloc[0]))
        curva, = ax.plot(xx, -k * w ** 2 * esc * np.exp(-xx ** 2 / (2 * w ** 2)), **{**E.AJUSTE, "color": color})
        puntos = ax.errorbar(g.xi_um, g.U_kT, g.err_U_kT, fmt=MARCA_EJE[eje], color=color, **E.PUNTOS)
        pares.append((curva, puntos))
        etiquetas.append(etiqueta)
    ax.set_xlabel(r"Posición de la partícula $\xi$ [µm]")
    ax.set_ylabel(r"Potencial $U$ [$k_BT$]")
    ax.set_xlim(-1.0, 9.0)
    leyenda_con_curvas(ax, pares, etiquetas, loc="lower right")
    E.guardar(fig, "pozo_de_potencial_patadas")


FIGURAS = [potencial_barrido_potencias, pasos_barrido_potencias, rigidez_potencia_barrido_8, mapa_de_fuerza_patadas,
           pozo_de_potencial_patadas]

if __name__ == "__main__":
    E.aplicar()
    pedidas = sys.argv[1:]
    for hacer in FIGURAS:
        if not pedidas or hacer.__name__ in pedidas:
            hacer()
