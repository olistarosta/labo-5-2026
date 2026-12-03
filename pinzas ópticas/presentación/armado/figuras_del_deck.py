"""Las figuras hechas a la medida de los huecos del deck de Google Slides (barrido de potencias 8, patadas, esquema de
la pinza), con el estilo de presentación/ESTILO_FIGURAS.md y la letra del deck (E.aplicar_deck).

Una función por figura, leyendo las tablas de <objetivo>/resultados/. Se guardan en pinzas ópticas/figuras/
(.svg, el que se sube al repositorio, y .png a 300 dpi con fondo transparente).

    python "pinzas ópticas/presentación/armado/figuras_del_deck.py"            # todas
    python "pinzas ópticas/presentación/armado/figuras_del_deck.py" pozo_de_potencial_patadas

Hasta el 2/12/2026 este script se llamaba figuras_presentacion.py, igual que el que hace las figuras de
presentación/recursos/figuras/. Ese sigue con su nombre y le pasa a este las figuras que no son suyas, así que
`figuras_presentacion.py pozo_de_potencial_patadas` sigue andando.

Decisiones que la guía no cubre:
- En estas cuatro figuras cada ajuste va del color de sus datos (no en tinta): hay un ajuste por serie.
  En la leyenda, cada entrada es la serie con su curva.
- En las de patadas el marcador dice la dirección de las patadas (círculo: eje x, cuadrado: eje y)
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

import logging
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)          # Sitka no está fuera de Windows

import estilo_presentacion as E

SALIDA = os.path.join(PINZAS, "figuras")                                        # (E.SALIDA se cambia recién en hacer())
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


def potencial_barrido_potencias(ancho=7.3, alto=4.2):
    """U(x) = −kT ln P(x) de cada escalón, con su parábola. Lo mismo que
    3 - potencial con barrido de potencias/figuras/ocho barridos/potencial_BARRIDO_POTENCIAS_8_x.svg."""
    d = pd.read_csv(os.path.join(POTENCIA, "ocho_potencial_%s_%s.csv" % (G_P.replace(" ", "_"), EJE_P)))
    fig, ax = E.figura(ancho, alto)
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


def pasos_barrido_potencias(ancho=7.3, alto=4.2):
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
    ancho_bin = 0.025                                                           # µm
    bordes = np.arange(-0.4, 0.4 + ancho_bin / 2, ancho_bin)
    centros = 0.5 * (bordes[1:] + bordes[:-1])
    xx = np.linspace(-0.4, 0.4, 400)

    fig, ax = E.figura(ancho, alto)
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
        dens, err = h / (len(paso) * ancho_bin), np.sqrt(h) / (len(paso) * ancho_bin)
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


def rigidez_potencia_barrido_8(ancho=7.3, alto=4.2, colores=None, con_ajuste=True, nombre="rigidez_potencia_barrido_8"):
    """Rigidez contra la potencia real en el barrido 8 (potencia medida con el medidor, los cinco escalones buenos
    en los dos ejes): x e y, cada uno con su ajuste lineal por el origen, del color de sus datos.
    Con `con_ajuste=False` van solo los datos, sin las rectas (así la usa correcciones/figuras_a_medida.py)."""
    esc = pd.read_csv(os.path.join(POTENCIA, "ocho_escalones.csv"))
    fig, ax = E.figura(ancho, alto)
    pp = np.array([0, 5.4])
    pares, etiquetas = [], []
    for k, (eje, color, marca) in enumerate(zip("xy", colores or (E.AZUL, E.OCRE), "oD")):
        s = esc[(esc.grabacion == "BARRIDO POTENCIAS 8") & (esc.eje == eje) & esc.limpio]
        if con_ajuste:
            b, eb, chi2, gl = _recta_por_el_origen(s.potencia_mW, s.kappa_pN_um, s.err_potencia_mW, s.err_kappa_final)
            print("barrido 8, %s: pendiente %.3f ± %.3f pN/µm por mW, chi2 = %.1f / %d" % (eje, b, eb, chi2, gl))
            curva, = ax.plot(pp, b * pp, **{**E.AJUSTE, "color": color})
        puntos = ax.errorbar(s.potencia_mW + 0.03 * (2 * k - 1), s.kappa_pN_um, s.err_kappa_final, s.err_potencia_mW,
                             fmt=marca, color=color, **E.PUNTOS)
        pares.append((curva, puntos) if con_ajuste else puntos)
        etiquetas.append("Eje %s" % eje)
    ax.set_xlabel(r"Potencia real $P$ [mW]")
    ax.set_ylabel(r"Rigidez $\kappa$ [pN/µm]")
    ax.set_xlim(0, 5.4)
    ax.set_ylim(0, 1.8)
    if con_ajuste:
        leyenda_con_curvas(ax, pares, etiquetas, loc="upper left")
    else:
        ax.legend(pares, etiquetas, loc="upper left")
    E.guardar(fig, nombre)


def posiciones_barrido_potencias(ancho=7.3, alto=4.2):
    """Distribución de las posiciones en cada escalón (sin la deriva lenta, como en el análisis), con la gaussiana de
    Boltzmann de la parábola ajustada al potencial: P(x) ∝ exp(−κ_B (x − x0)²/2kT)."""
    import potencia as po
    cu, _ = po.tabla_cuadros(grabaciones=po.NUEVOS, sufijo="_19-11")
    esc = pd.read_csv(os.path.join(POTENCIA, "ocho_escalones.csv"))
    pot = pd.read_csv(os.path.join(POTENCIA, "ocho_potencial_%s_%s.csv" % (G_P.replace(" ", "_"), EJE_P)))
    ancho_bin = 0.025
    bordes = np.arange(-0.4, 0.4 + ancho_bin / 2, ancho_bin)
    centros = 0.5 * (bordes[1:] + bordes[:-1])
    xx = np.linspace(-0.4, 0.4, 400)
    fig, ax = E.figura(ancho, alto)
    pares, etiquetas, filas = [], [], []
    for k, (n, color, marca) in enumerate(zip(ESCALONES_P, E.SERIES, E.MARCAS)):
        e = esc[(esc.grabacion == G_P) & (esc.escalon == n) & (esc.eje == EJE_P)].iloc[0]
        d = cu[(cu.grabacion == G_P) & (cu.t_s >= e.t_ini_usado_s) & (cu.t_s < e.t_fin_usado_s)]
        t, x = d.t_s.values, d["%sc_um" % EJE_P].values
        t, x = t[np.isfinite(x)], x[np.isfinite(x)]
        x = po.quitar_tendencia(t, x, 2)
        s = pot[pot.escalon == n]
        a, b, _ = np.polyfit(s.x_um, s.U_parabola_kT, 2)          # U/kT = a x² + b x + c  ->  κ_B = 2 a kT
        x0, var = -b / (2 * a), 1 / (2 * a)
        kappa = 2 * a * po.KT_PN_UM(T)
        h, _ = np.histogram(x, bordes)
        dens, err = h / (len(x) * ancho_bin), np.sqrt(h) / (len(x) * ancho_bin)
        hay = h > 0
        curva, = ax.plot(xx, np.exp(-(xx - x0) ** 2 / (2 * var)) / np.sqrt(2 * np.pi * var), **{**E.AJUSTE, "color": color})
        puntos = ax.errorbar(centros[hay] + 0.003 * (k - 1), dens[hay], err[hay], fmt=marca, color=color, **E.PUNTOS)
        pares.append((curva, puntos))
        etiquetas.append("%.2f mW" % e.potencia_mW)
        filas.append(dict(potencia_mW=e.potencia_mW, cuadros=len(x), kappa_boltzmann_pN_um=kappa, sigma_nm=1e3 * np.sqrt(var),
                          kappa_equiparticion=e.kappa_pN_um, err_kappa_equiparticion=e.err_kappa_final))
    ax.set_xlabel(r"Posición $x$ [µm]")
    ax.set_ylabel("Densidad de probabilidad [1/µm]")
    ax.set_xlim(-0.4, 0.4)
    ax.set_ylim(0, None)
    leyenda_con_curvas(ax, pares, etiquetas, loc="upper right")
    E.guardar(fig, "posiciones_barrido_potencias")
    print(pd.DataFrame(filas).round(4).to_string(index=False))


def _casilla(lado, ventana, grilla, barra):
    """Una casilla cuadrada de `lado` pulgadas que muestra `ventana` µm, con grilla cada `grilla` µm y una barra de
    escala de `barra` µm abajo a la izquierda, en lugar de ejes."""
    import matplotlib.pyplot as plt
    fig = plt.figure(figsize=(lado, lado))
    ax = fig.add_axes((0, 0, 1, 1))
    h = ventana / 2
    ax.set_xlim(-h, h)
    ax.set_ylim(h, -h)                                         # y de la imagen: hacia abajo, como en el video
    ax.set_aspect("equal")
    # fondo opaco (la diapositiva atrás es una foto desenfocada): un rectángulo, que guardar(transparent=True) no borra
    ax.add_patch(plt.Rectangle((-h, -h), ventana, ventana, color="#FAF9F7", zorder=0))
    ax.set_xticks(np.arange(-h, h + 1e-9, grilla))
    ax.set_yticks(np.arange(-h, h + 1e-9, grilla))
    ax.tick_params(length=0, labelbottom=False, labelleft=False)
    ax.grid(color="#E9E6E1", lw=0.5)                          # más tenue que la de los gráficos: aquí solo da la escala
    for s in ax.spines.values():
        s.set_color("#C9C6C0")
        s.set_linewidth(1.2)
    x0, y0 = -h + 0.045 * ventana, h - 0.055 * ventana
    ax.plot([x0, x0 + barra], [y0, y0], color=E.TINTA, lw=1.6, solid_capstyle="butt", zorder=4)
    ax.text(x0, y0 - 0.025 * ventana, "%g µm" % barra, ha="left", va="bottom", fontsize=9, color=E.TINTA, zorder=4)
    return fig, ax


def trayectorias_barrido_potencias(lado=1.30):
    """Una casilla por trayectoria, todas a la misma escala (ventana de 1.2 µm, grilla de 0.2 µm, barra de 0.2 µm):
    la partícula del barrido 8 atrapada a 4.85, 2.31 y 1.56 mW, 24 s de cada escalón (330 cuadros; x e y sin la deriva
    lenta, como en el análisis; la cruz roja es el centro de la trampa), y la misma partícula libre, los primeros 3 s
    con el láser apagado (desde 180.5 s, 41 cuadros: más tiempo no entra en la ventana), sin su deriva (la recta de su
    velocidad media en 24 s)."""
    import potencia as po
    cu, _ = po.tabla_cuadros(grabaciones=po.NUEVOS, sufijo="_19-11")
    esc = pd.read_csv(os.path.join(POTENCIA, "ocho_escalones.csv"))
    dur, dur_libre, ventana = 24.0, 3.0, 1.2
    for n, color in zip(ESCALONES_P, E.SERIES):
        e = esc[(esc.grabacion == G_P) & (esc.escalon == n) & (esc.eje == EJE_P)].iloc[0]
        d = cu[(cu.grabacion == G_P) & (cu.t_s >= e.t_ini_usado_s) & (cu.t_s < e.t_ini_usado_s + dur)]
        t = d.t_s.values
        x, y = po.quitar_tendencia(t, d.xc_um.values, 2), po.quitar_tendencia(t, d.yc_um.values, 2)
        fig, ax = _casilla(lado, ventana, 0.2, 0.2)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):        # la cruz del láser, con el centro libre
            ax.plot([0.045 * dx, 0.11 * dx], [0.045 * dy, 0.11 * dy], color=E.ROJO, lw=1.3, zorder=4, solid_capstyle="butt")
        ax.plot(x, y, color=color, lw=0.55, alpha=0.9, zorder=3)
        E.guardar(fig, "trayectoria_%s_mW" % ("%.2f" % e.potencia_mW).replace(".", "_"))
        print("  %.2f mW: %d cuadros, desvío x %.0f nm, y %.0f nm" % (e.potencia_mW, len(t), 1e3 * np.nanstd(x), 1e3 * np.nanstd(y)))
    tr = pd.read_csv(os.path.join(PINZAS, "datos", G_P, "trayectorias.csv"))
    p = tr[(tr.particula == 1) & (tr.t_s >= 180.5) & (tr.t_s < 180.5 + dur)]     # láser apagado desde 180.48 s
    t = p.t_s.values
    x = p.x_um.values - np.polyval(np.polyfit(t, p.x_um.values, 1), t)
    y = p.y_um.values - np.polyval(np.polyfit(t, p.y_um.values, 1), t)
    x, y = x[t < 180.5 + dur_libre], y[t < 180.5 + dur_libre]
    t = t[t < 180.5 + dur_libre]
    x, y = x - x[0], y - y[0]
    cx, cy = 0.5 * (x.max() + x.min()), 0.5 * (y.max() + y.min())        # centrada en la casilla
    fig, ax = _casilla(lado, ventana, 0.2, 0.2)
    ax.plot(x - cx, y - cy, color=E.TINTA, lw=0.55, alpha=0.9, zorder=3)
    ax.plot(-cx, -cy, "o", color=E.TINTA, ms=3, zorder=4)             # dónde empieza
    E.guardar(fig, "trayectoria_libre")
    print("  libre: %d cuadros, extensión %.2f × %.2f µm" % (len(t), np.ptp(x), np.ptp(y)))


def simulacion_trampa(ancho=7.0, alto=4.2):
    """Una trayectoria simulada de un browniano en un pozo armónico (Ornstein–Uhlenbeck, paso exacto), con los valores
    del barrido 8 a 4.85 mW: κ = 1.1 pN/µm, γ = 6.4e-8 N·s/m (τ_c = γ/κ = 58 ms). La banda es ±σ, σ² = kT/κ."""
    kT = 1.380649e-23 * T * 1e18                                   # pN·µm
    kappa, gamma = 1.1, 6.4e-8 * 1e6                               # pN/µm, pN·s/µm
    tau, var = gamma / kappa, kT / kappa
    dt, n = 1e-3, 6000
    a = np.exp(-dt / tau)
    rng = np.random.default_rng(7)
    x = np.zeros(n)
    for i in range(1, n):
        x[i] = a * x[i - 1] + np.sqrt(var * (1 - a ** 2)) * rng.standard_normal()
    t = dt * np.arange(n)
    fig, ax = E.figura(ancho, alto)
    s = 1e3 * np.sqrt(var)
    ax.axhspan(-s, s, color=E.REGLA, alpha=0.6, lw=0, zorder=1, label=r"$\pm\sigma$,  $\sigma^2 = k_BT/\kappa$")
    ax.plot(t, 1e3 * x, color=E.AZUL, lw=0.8, zorder=2, label="Trayectoria simulada")
    ax.axhline(0, color=E.ROJO, lw=1.2, zorder=3, label="Centro de la trampa")
    ax.set_xlabel(r"Tiempo $t$ [s]")
    ax.set_ylabel(r"Posición $x$ [nm]")
    ax.set_xlim(0, t[-1])
    ax.set_ylim(-260, 260)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3)
    E.guardar(fig, "simulacion_trampa")
    print("simulación: τ_c = %.0f ms, σ = %.0f nm (desvío de la serie: %.0f nm)" % (1e3 * tau, s, 1e3 * x.std()))


# el haz de las dos figuras de la pinza: gaussiano sin dependencia en z, I = I0 exp(−2ρ²/w0²) (w0 = 0.4 µm, ilustrativo)
H_PINZA, L_PINZA, W0_PINZA = 0.03, 3.5, 0.4


def esquema_pinza(ancho=3.0, alto=2.6):
    """El haz (sin z) en el plano x–z y una esfera dieléctrica de radio a = 1.5 µm corrida 1 µm, polarizada, con la
    fuerza hacia el eje. Va arriba de pozos_pinza en la diapositiva."""
    from matplotlib.colors import LinearSegmentedColormap
    L, w0 = L_PINZA, W0_PINZA
    x = np.arange(-L, L + H_PINZA / 2, H_PINZA)
    fig, a1 = E.figura(ancho, alto)
    luz = LinearSegmentedColormap.from_list("luz", ["#FFFFFF00", E.ROJO])
    a1.imshow(np.tile(np.exp(-2 * x ** 2 / w0 ** 2) ** 0.5, (len(x), 1)), extent=(-L, L, L, -L), cmap=luz, vmin=0, vmax=1,
              interpolation="bilinear", zorder=1)
    xs, a = 1.0, 1.5
    a1.add_patch(E.plt.Circle((xs, 0), a, fill=False, ec=E.TINTA, lw=1.4, zorder=3))
    # polarización: carga de superficie σ = P·n ∝ cos θ (P a lo largo del campo, en x); más grandes donde |cos θ| es mayor
    for th in np.radians(np.arange(0, 360, 20)):
        cth = np.cos(th)
        if abs(cth) < 0.3:
            continue
        a1.text(xs + (a + 0.22) * cth, (a + 0.22) * np.sin(th), "+" if cth > 0 else "−", ha="center", va="center",
                color=E.TINTA, fontsize=8 + 4 * abs(cth), zorder=3)
    a1.annotate("", xy=(0.75, -2.55), xytext=(-0.75, -2.55), arrowprops=dict(arrowstyle="<|-|>", color=E.ROJO, lw=1.2), zorder=4)
    a1.text(0.95, -2.55, r"$\vec E$", color=E.ROJO, fontsize=12, va="center", zorder=4)
    a1.annotate("", xy=(0.05, 0), xytext=(xs, 0), arrowprops=dict(arrowstyle="-|>", color=E.TINTA, lw=1.6), zorder=4)
    a1.text((xs + 0.05) / 2, -0.25, "F", ha="center", va="bottom", color=E.TINTA, fontsize=12, style="italic", zorder=4)
    a1.annotate("", xy=(-2.6, -1.2), xytext=(-2.6, -3.2), arrowprops=dict(arrowstyle="-|>", color=E.ROJO, lw=1.4))
    a1.text(-2.45, -2.2, "luz", color=E.ROJO, fontsize=11, va="center")
    a1.set_xlim(-3, 3); a1.set_ylim(3.2, -3.4)
    a1.set_aspect("equal"); a1.grid(False)
    a1.set_xlabel(r"$x$ [µm]"); a1.set_ylabel(r"$z$ [µm]")
    E.guardar(fig, "esquema_pinza")


def pozos_pinza(ancho=5.8, alto=1.9):
    """El pozo con el modelo de la diapositiva: la energía de la esfera polarizada es
    U(x) = −(n_p² − n_m²)/(2 n_m c) ∫_esfera I dV, la intensidad sumada sobre el volumen de la esfera, que con el haz
    sin z es ∫ I(ρ) · (cuerda de la esfera) d²ρ. U(x) normalizado para tres radios: si w0 ≪ a, el ancho del pozo lo
    pone la esfera."""
    from scipy.signal import fftconvolve
    L, w0 = L_PINZA, W0_PINZA
    x = np.arange(-L, L + H_PINZA / 2, H_PINZA)
    X, Y = np.meshgrid(x, x, indexing="ij")
    I = np.exp(-2 * (X ** 2 + Y ** 2) / w0 ** 2)
    c = len(x) // 2
    fig, a2 = E.figura(ancho, alto)
    for r, color in zip((0.2, 0.75, 1.5), E.SERIES):
        U = -fftconvolve(I, 2 * np.sqrt(np.clip(r ** 2 - X ** 2 - Y ** 2, 0, None)), mode="same")[:, c]
        a2.plot(x, U / abs(U.min()), color=color, lw=1.8, label="Radio $a$ = %g µm" % r)
    a2.set_xlim(-3, 3); a2.set_ylim(-1.08, 0.08)
    a2.set_xlabel(r"Posición de la esfera $x$ [µm]"); a2.set_ylabel(r"$U(x)\,/\,|U(0)|$")
    a2.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, columnspacing=1.2)   # adentro tapa las curvas
    E.guardar(fig, "pozos_pinza")


FORMULAS = {   # para la diapositiva de la pinza: en Google Slides no hay fracciones verticales, van como imagen (dos renglones)
    "formula_potencial": r"$U(x) = -\,\dfrac{n_p^2 - n_m^2}{2\,n_m\,c}\int_{|\vec{r} - x\,\hat{x}| \,\leq\, a} I(\vec{r})\; d^3r,"
                         r"\qquad \mathrm{si}\;\; I = I_0\, e^{-2\rho^2/w_0^2} \;\;\mathrm{y}\;\; w_0 \ll a:$",
    "formula_potencial_2": r"$U(x) \;\approx\; -\,U_0\sqrt{1 - \dfrac{x^2}{a^2}} \;\approx\; -\,U_0 + \dfrac{1}{2}\,\kappa\,x^2,"
                           r"\qquad \kappa = \dfrac{U_0}{a^2}$",
}


def formulas(tamano=18):
    """Cada fórmula de FORMULAS como imagen transparente, en tinta, del tamaño de letra con que va en la diapositiva."""
    for nombre, f in FORMULAS.items():
        ruta = os.path.join(E.SALIDA, nombre)
        with E.plt.rc_context({"mathtext.fontset": "stix", "mathtext.default": "it"}):     # se lee al dibujar
            fig = E.plt.figure(figsize=(10, 1))
            fig.text(0, 0.5, f, fontsize=tamano, color=E.TINTA, va="center")
            fig.savefig(ruta + ".png", dpi=300, transparent=True, bbox_inches="tight", pad_inches=0.03)
            fig.savefig(ruta + ".svg", transparent=True, bbox_inches="tight", pad_inches=0.03)
            E.plt.close(fig)
        from PIL import Image
        w, h = Image.open(ruta + ".png").size
        print("escrita %s: %.2f x %.2f in" % (nombre, w / 300, h / 300))


# ------------------------------------------------------------------------- objetivo 2: potencial con patadas
# versión «misma cantidad» de los tramos (4 intervalos por tramo, ancho mínimo 0.15 µm), y su ajuste directo a los
# tramos sin ponderar (ajustar_tramos en «fuerza y pozo.ipynb»; en las figuras viejas, la curva punteada)
GRUPOS = (("BARRIDO 1", "x", E.AZUL, "Barrido 1 (eje x)"),
          ("BARRIDO STEPSIZE 2", "x", E.OCRE, "Barrido stepsize 2 (eje x)"),
          ("BARRIDO STEPSIZE 3", "y", E.VERDE, "Barrido stepsize 3 (eje y)"))
MARCA_EJE = {"x": "o", "y": "s"}
KB = 1.380649e-23


def _ajuste_tramos(g):
    from scipy.optimize import curve_fit
    from pinzas_fuerza import fuerza_modelo
    (k, w), cov = curve_fit(fuerza_modelo, g.xi_um.values, g.u_um_s.values, p0=[35.0, 1.2])
    return k, w, np.sqrt(np.diag(cov))


def _serie(tabla, nombre, eje):
    return tabla[(tabla.grabacion == nombre) & (tabla.eje == eje)].sort_values("xi_um")


def mapa_de_fuerza_patadas(ancho=7.3, alto=4.2):
    """F/γ en cada tramo de ξ, con el ajuste gaussiano a los tramos."""
    from pinzas_fuerza import fuerza_modelo
    m = pd.read_csv(os.path.join(PATADAS, "pozo_mapa_misma_cantidad.csv"))
    xx = np.linspace(-0.6, 9.0, 500)
    fig, ax = E.figura(ancho, alto)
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


def pozo_de_potencial_patadas(ancho=7.3, alto=4.2):
    """U(ξ) en kT: la integral de los tramos, con la integral exacta del ajuste gaussiano a los tramos,
    U = −γ k w² exp(−ξ²/2w²), con el γ de las partículas libres (el mismo que pasa los puntos a kT)."""
    p = pd.read_csv(os.path.join(PATADAS, "pozo_potencial_misma_cantidad.csv"))
    m = pd.read_csv(os.path.join(PATADAS, "pozo_mapa_misma_cantidad.csv"))
    f = pd.read_csv(os.path.join(PATADAS, "fuerza_en_pN.csv"))
    gamma = f.loc[f["gamma de"] == "partículas libres (central)", "gamma [1e-8 N·s/m]"].iloc[0] * 1e-8
    esc = gamma * 1e-12 / (KB * T)                                              # (µm/s)·µm → kT
    xx = np.linspace(-1.0, 9.0, 500)
    fig, ax = E.figura(ancho, alto)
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


# el tamaño del hueco de cada una en el deck de Google Slides [pulgadas]
TAMANOS = {"esquema_pinza": (3.00, 2.60), "pozos_pinza": (5.80, 1.90), "simulacion_trampa": (7.00, 4.20),
           "posiciones_barrido_potencias": (5.37, 3.00), "pasos_barrido_potencias": (5.37, 3.00),
           "potencial_barrido_potencias": (5.37, 3.00), "rigidez_potencia_barrido_8": (5.37, 3.00),
           "mapa_de_fuerza_patadas": (5.98, 3.43), "pozo_de_potencial_patadas": (5.98, 3.43)}

FIGURAS = [formulas, esquema_pinza, pozos_pinza, simulacion_trampa, trayectorias_barrido_potencias, posiciones_barrido_potencias, potencial_barrido_potencias, pasos_barrido_potencias, rigidez_potencia_barrido_8, mapa_de_fuerza_patadas,
           pozo_de_potencial_patadas]


def hacer(pedidas=()):
    """Hace las figuras pedidas (todas, si no se pide ninguna) con la letra del deck y en la carpeta de este script.
    Deja la carpeta de salida del estilo como estaba, por si lo llama figuras_presentacion.py."""
    antes, E.SALIDA = E.SALIDA, SALIDA
    E.aplicar_deck()
    try:
        for figura in FIGURAS:
            if not pedidas or figura.__name__ in pedidas:
                figura(*TAMANOS.get(figura.__name__, ()))
    finally:
        E.SALIDA = antes


if __name__ == "__main__":
    hacer(sys.argv[1:])
