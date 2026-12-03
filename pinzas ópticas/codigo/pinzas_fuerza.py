"""Fuerza de la trampa por arrastre: qué le pasa a la partícula atrapada cuando se mueve la platina.

    from pinzas_fuerza import *
    s = seguir('BARRIDO 1')              # la partícula atrapada cuadro a cuadro, también cuando se aparta
    f = intervalos('BARRIDO 1')          # una fila por par de cuadros consecutivos alrededor de cada patada
    guardar_fuerza('BARRIDO 1')          # escribe datos/BARRIDO 1/seguida.csv y fuerza_intervalos.csv

La física (número de Reynolds ~1e-4: sin inercia). Sobre la partícula actúan la trampa y el arrastre
del fluido, que se mueve con la platina a velocidad v_f:

    0 = F_trampa(x) + γ (v_f − dx/dt)        →        F_trampa(x) / γ = dx/dt − v_f

Entre dos cuadros consecutivos se miden las dos cosas: cuánto se movió la partícula (Δx, de
trampa_detecciones.csv) y cuánto se corrió la imagen (s, de platina.csv). Entonces

    u = (Δx − s) / dt        [µm/s]

es la fuerza de la trampa dividida γ, promediada en ese intervalo, y se asigna a la posición media
de la partícula en el intervalo. u tiene unidades de velocidad: es la velocidad con la que la
trampa sola movería a la partícula en fluido quieto. Para pasar a pN hace falta γ (ver fuerza y pozo).

Límite: con 10 a 12.5 cuadros por segundo y patadas de 0.2 a 0.5 s, la partícula recorre varios µm
por intervalo, así que u es un promedio sobre un tramo del pozo, no la fuerza en un punto.
"""
import os

import numpy as np
import pandas as pd

from pinzas_datos import CATALOGO, DATOS, ESCALA_UM, cargar, patadas, atrapada, emparejar_cuaderno

SALTO_MAX_PX = 50.0          # lo más que puede moverse la partícula seguida de un cuadro al siguiente
ANCLA_PX = 8.0               # una detección a menos de esto del equilibrio y con mancha roja ES la atrapada
LEJOS_PX = 110.0             # si se aleja más que esto del equilibrio, se deja de seguir
SALTO_ATRAS_PX = 25.0        # salto máximo al seguir hacia atrás (≈ 2.4 µm por cuadro): la vuelta es más lenta que la patada,
                             # y un salto más chico evita pasarse a otra partícula cercana
HUECO_MAX = 2                # cuadros seguidos sin detección que se saltean al seguir hacia atrás (y que se aceptan al alargar la ventana)
DESPUES_MAX = 60             # cuadros después de la patada hasta los que se alarga la ventana si la partícula tarda en volver
ROJO_MIN = 0.3


def seguir(nombre, tabla=None, detecciones='trampa_detecciones.csv', hacia_atras=True):
    """La partícula atrapada cuadro a cuadro, usando las detecciones sin enlazar de la ventana de la
    trampa (trampa_detecciones.csv). Regla:
      1. si hay una detección a menos de ANCLA_PX del equilibrio y hay mancha roja, es la atrapada;
      2. si no, se sigue a la que venía (la más cercana a su posición anterior, a menos de SALTO_MAX_PX);
      3. si no hay ninguna, o se alejó más de LEJOS_PX, se la da por perdida;
      4. (hacia_atras) una vez perdida, solo se la vuelve a tomar cuando está anclada otra vez; desde ese
         cuadro se la sigue HACIA ATRÁS (la más cercana, a menos de SALTO_ATRAS_PX por cuadro) para recuperar
         la vuelta: si en un par de cuadros de la patada no se la detectó, sin esto se pierde toda la vuelta.
         Se saltean hasta HUECO_MAX cuadros seguidos sin detección (con un salto permitido proporcional).
    Devuelve una fila por cuadro: cuadro, t_s, x_um, y_um (respecto del equilibrio), z,
    estado ('anclada' = regla 1, 'seguida' = regla 2, 'seguida_atras' = regla 4, '' = no hay), rojo,
    plat_dx_um, plat_dy_um, plat_corr."""
    d = cargar(nombre)
    a = atrapada(nombre) if tabla is None else tabla
    x0, y0 = float(a.x0_px.iloc[0]), float(a.y0_px.iloc[0])
    det = pd.read_csv(os.path.join(DATOS, nombre, detecciones))
    por_cuadro = {c: g[['x_px', 'y_px', 'z']].values for c, g in det.groupby('cuadro')}
    n = len(a)
    rojo = a.rojo.values
    x, y, z = np.full(n, np.nan), np.full(n, np.nan), np.full(n, np.nan)
    estado = np.array([''] * n, dtype=object)
    prev = None
    for c in range(n):
        cand = por_cuadro.get(c)
        if cand is None:
            prev = None
            continue
        r0 = np.hypot(cand[:, 0] - x0, cand[:, 1] - y0)
        k = int(np.argmin(r0))
        if r0[k] < ANCLA_PX and rojo[c] > ROJO_MIN:
            x[c], y[c], z[c], estado[c] = cand[k, 0], cand[k, 1], cand[k, 2], 'anclada'
            prev = (cand[k, 0], cand[k, 1])
            continue
        if prev is None:
            continue
        rp = np.hypot(cand[:, 0] - prev[0], cand[:, 1] - prev[1])
        k = int(np.argmin(rp))
        if rp[k] > SALTO_MAX_PX or r0[k] > LEJOS_PX:
            prev = None
            continue
        x[c], y[c], z[c], estado[c] = cand[k, 0], cand[k, 1], cand[k, 2], 'seguida'
        prev = (cand[k, 0], cand[k, 1])
    if hacia_atras:
        for c in range(n - 1, 0, -1):
            if not (estado[c] and not estado[c - 1]):        # c tiene partícula y el anterior no: seguir hacia atrás
                continue
            prev, j, faltan = (x[c], y[c]), c - 1, 0
            while j >= 0 and not estado[j]:
                cand = por_cuadro.get(j)
                k = None
                if cand is not None:
                    rp = np.hypot(cand[:, 0] - prev[0], cand[:, 1] - prev[1])
                    k = int(np.argmin(rp))
                    if rp[k] > SALTO_ATRAS_PX * (faltan + 1) or np.hypot(cand[k, 0] - x0, cand[k, 1] - y0) > LEJOS_PX:
                        k = None
                if k is None:                                   # no está en este cuadro: saltearlo, hasta HUECO_MAX seguidos
                    faltan += 1
                    if faltan > HUECO_MAX:
                        break
                    j -= 1
                    continue
                x[j], y[j], z[j], estado[j] = cand[k, 0], cand[k, 1], cand[k, 2], 'seguida_atras'
                prev, faltan = (cand[k, 0], cand[k, 1]), 0
                j -= 1
    out = pd.DataFrame(dict(cuadro=np.arange(n), t_s=a.t_s.values, x_um=(x - x0) * ESCALA_UM, y_um=(y - y0) * ESCALA_UM,
                            z=z, estado=estado, rojo=rojo))
    for c in ('plat_dx_um', 'plat_dy_um', 'plat_corr'):
        out[c] = a[c].values
    return out


def _hueco_mas_largo(v):
    """Cantidad máxima de NaN seguidos en v."""
    largo = mayor = 0
    for falta in ~np.isfinite(v):
        largo = largo + 1 if falta else 0
        mayor = max(mayor, largo)
    return mayor


def intervalos(nombre, antes=3, despues=15, seguida=None, tabla_patadas=None, despues_max=DESPUES_MAX):
    """Una fila por par de cuadros consecutivos (i, i+1) alrededor de cada patada confiable que
    empezó con una partícula atrapada: desde `antes` cuadros antes hasta `despues` cuadros después.
    Si la partícula tarda más que eso en volver a estar anclada (se alejó mucho y vuelve despacio por
    la cola del pozo), la ventana se alarga hasta 3 cuadros después de que se ancla, con un tope de
    `despues_max` cuadros, siempre que se la haya seguido desde el fin de la patada sin cortes de más de
    HUECO_MAX cuadros (así no se alarga si se escapó y la que se ancla después es otra). Solo cambia las
    patadas de vuelta lenta.

    Columnas
      grabacion, patada (n de patadas.csv), cuadro (i), t_s, dt_s (tiempo entre los dos cuadros)
      e_x, e_y          dirección de la patada (versor del desplazamiento total de la imagen)
      xi_um             posición media de la partícula en el intervalo, a lo largo de la patada
      eta_um            ídem, perpendicular
      xi_ini_um, xi_fin_um   posición a lo largo en el cuadro i y en el i+1
      vf_um_s           velocidad del fluido en el intervalo, a lo largo (corrimiento / dt)
      u_par_um_s        (Δxi − corrimiento) / dt: fuerza de la trampa / γ a lo largo (ver arriba)
      u_perp_um_s       ídem perpendicular
      fase              'antes', 'durante' (la platina se mueve) o 'despues'
      estado_ini, estado_fin   'anclada', 'seguida' o 'seguida_atras' en cada extremo
    """
    s = seguir(nombre) if seguida is None else seguida
    p = patadas(nombre) if tabla_patadas is None else tabla_patadas
    dt = float(np.median(np.diff(s.t_s.values)))
    filas = []
    for r in p.itertuples():
        if not (r.confiable and r.antes):
            continue
        norma = np.hypot(r.dx_um, r.dy_um)
        ex, ey = r.dx_um / norma, r.dy_um / norma
        fin = r.cuadro_fin + despues
        tramo = s.iloc[r.cuadro_fin:min(r.cuadro_fin + despues_max, len(s))]
        anc = np.flatnonzero((tramo.estado == 'anclada').values)
        if len(anc) and r.cuadro_fin + anc[0] + 3 > fin and _hueco_mas_largo(tramo.x_um.values[:anc[0] + 1]) <= HUECO_MAX:
            fin = r.cuadro_fin + anc[0] + 3
        for i in range(max(r.cuadro_ini - 1 - antes, 0), min(fin, len(s) - 1)):
            a, b = s.iloc[i], s.iloc[i + 1]
            if not (np.isfinite(a.x_um) and np.isfinite(b.x_um)):
                continue
            xi_a, xi_b = a.x_um * ex + a.y_um * ey, b.x_um * ex + b.y_um * ey
            et_a, et_b = -a.x_um * ey + a.y_um * ex, -b.x_um * ey + b.y_um * ex
            sp = b.plat_dx_um * ex + b.plat_dy_um * ey                # corrimiento entre i e i+1
            sn = -b.plat_dx_um * ey + b.plat_dy_um * ex
            fase = 'antes' if i + 1 < r.cuadro_ini else ('durante' if i + 1 <= r.cuadro_fin else 'despues')
            filas.append(dict(grabacion=nombre, patada=r.n, cuadro=i, t_s=a.t_s, dt_s=dt, e_x=ex, e_y=ey,
                              xi_um=0.5 * (xi_a + xi_b), eta_um=0.5 * (et_a + et_b), xi_ini_um=xi_a, xi_fin_um=xi_b,
                              vf_um_s=sp / dt, u_par_um_s=(xi_b - xi_a - sp) / dt, u_perp_um_s=(et_b - et_a - sn) / dt,
                              fase=fase, estado_ini=a.estado, estado_fin=b.estado))
    return pd.DataFrame(filas)


def resumen_patadas(nombre, seguida=None, tabla_patadas=None):
    """patadas.csv con lo que hizo la partícula, medido con el seguimiento de la ventana de la trampa:
      xi_max_um         mayor apartamiento a lo largo de la patada, durante ella y hasta 1 s después
      volvio            ¿está de nuevo anclada entre 1 y 3 s después? O, si vuelve despacio (desde ~5 µm tarda
                        3 a 6 s), ¿se ancla antes de DESPUES_MAX cuadros, seguida sin cortes largos desde el fin
                        de la patada, y se queda anclada? Sin esto, las vueltas lentas quedaban como escapes.
      t_vuelta_s        cuánto tardó en volver a estar anclada desde el fin de la patada (NaN si no volvió)
      resultado         'no se aparto' (xi_max < 0.3 µm), 'se aparto y volvio', 'escapo', o
                        'sin particula' (no había ninguna atrapada antes)"""
    s = seguir(nombre) if seguida is None else seguida
    p = (patadas(nombre) if tabla_patadas is None else tabla_patadas).copy()
    dt = float(np.median(np.diff(s.t_s.values)))
    f1 = int(round(1 / dt))
    xi_max, volvio, t_vuelta, res = [], [], [], []
    for r in p.itertuples():
        norma = np.hypot(r.dx_um, r.dy_um)
        ex, ey = r.dx_um / norma, r.dy_um / norma
        w = s.iloc[max(r.cuadro_ini - 1, 0):r.cuadro_fin + f1]
        xi = (w.x_um * ex + w.y_um * ey).dropna()
        xm = float(xi.loc[xi.abs().idxmax()]) if len(xi) else np.nan
        # volvió (regla de siempre): anclada la mayor parte del tiempo entre 1 y 3 s después
        post = s.iloc[r.cuadro_fin + f1:r.cuadro_fin + 3 * f1]
        v = bool(len(post) and (post.estado == 'anclada').mean() > 0.5)
        desp = s.iloc[r.cuadro_fin + 1:r.cuadro_fin + 1 + DESPUES_MAX + f1]
        est, xs = desp.estado.values, desp.x_um.values
        anc = np.flatnonzero(est == 'anclada')
        tv = (anc[0] + 1) * dt if v and len(anc) else np.nan
        if not v:
            # o vuelta lenta: se ancla después de más de 1 s y antes de DESPUES_MAX cuadros, seguida desde el fin de la
            # patada sin cortes de más de HUECO_MAX cuadros (si no, la que se ancla puede ser otra), y se queda anclada
            for j in np.flatnonzero(est[:DESPUES_MAX] == 'anclada'):
                if j + 1 >= f1 and (est[j:j + f1] == 'anclada').mean() > 0.5 and _hueco_mas_largo(xs[:j + 1]) <= HUECO_MAX:
                    v, tv = True, (j + 1) * dt
                    break
        xi_max.append(xm), volvio.append(v), t_vuelta.append(tv)
        res.append('sin particula' if not r.antes else ('escapo' if not v else
                                                        ('no se aparto' if abs(xm) < 0.3 else 'se aparto y volvio')))
    p['xi_max_um'], p['volvio'], p['t_vuelta_s'], p['resultado'] = xi_max, volvio, t_vuelta, res
    return p


# ---------------------------------------------------------------- modelo del pozo
def fuerza_modelo(xi, k, w):
    """Fuerza de un pozo gaussiano dividida γ [µm/s]:  u(ξ) = −k ξ exp(−ξ² / 2w²).
    Potencial U(ξ) = −γ k w² exp(−ξ²/2w²): cerca del centro es un resorte de constante κ = γ k;
    la fuerza es máxima en ξ = w y vale γ k w e^(−1/2); la profundidad del pozo es γ k w².
    k [1/s] = κ/γ = 1/τ_c (la inversa del tiempo de relajación);  w [µm] = ancho del pozo."""
    xi = np.asarray(xi, float)
    return -k * xi * np.exp(-xi ** 2 / (2 * w ** 2))


def avanzar(xi0, vf, dt, k, w, pasos=40):
    """Dónde termina la partícula después de dt si arranca en xi0 y el fluido va a velocidad vf
    (constante en el intervalo):  dξ/dt = vf + u(ξ).  Runge-Kutta 4. Todo vectorizado."""
    xi = np.array(xi0, float)
    vf, h = np.asarray(vf, float), np.asarray(dt, float) / pasos
    g = lambda x: vf + fuerza_modelo(x, k, w)
    for _ in range(pasos):
        k1 = g(xi)
        k2 = g(xi + 0.5 * h * k1)
        k3 = g(xi + 0.5 * h * k2)
        k4 = g(xi + h * k3)
        xi = xi + h * (k1 + 2 * k2 + 2 * k3 + k4) / 6
    return xi


def ajustar_pozo(f, k0=35.0, w0=1.2, escala_um=0.3, n_boot=200, semilla=0):
    """Ajusta k y w del pozo gaussiano a los intervalos de `f` (tabla de `intervalos`): para cada
    intervalo se integra el movimiento desde su posición inicial y se compara dónde debería terminar
    la partícula con dónde terminó. Así el ajuste no supone que la fuerza es constante en el
    intervalo (la partícula recorre varios µm). Pérdida robusta (soft-L1, escala_um): un intervalo
    mal seguido no manda. Error: bootstrap remuestreando PATADAS enteras (los intervalos de una
    misma patada no son independientes); se informa el medio ancho del intervalo 16–84 %.
    Sesgo medido con patadas sintéticas (fuerza y pozo, sección 3): k sale hasta 5 % por debajo del
    verdadero, w hasta 4 % y u_max entre 4 y 8 %, porque la posición de cada cuadro es un promedio
    durante la exposición y la velocidad del fluido se toma constante dentro del intervalo.
    Devuelve dict: k, w, err_k, err_w, u_max (= k w e^-1/2), err_u_max, k_w2 (= k w², profundidad/γ),
    err_k_w2, n_intervalos, n_patadas, residuo_um (desvío robusto de los residuos)."""
    from scipy.optimize import least_squares
    f = f[np.isfinite(f.xi_ini_um) & np.isfinite(f.xi_fin_um)]
    datos = f[['xi_ini_um', 'vf_um_s', 'dt_s', 'xi_fin_um']].values
    grupos = (f.grabacion.astype(str) + '#' + f.patada.astype(str)).values

    def ajustar(d):
        res = lambda p: avanzar(d[:, 0], d[:, 1], d[:, 2], np.exp(p[0]), np.exp(p[1])) - d[:, 3]
        return least_squares(res, [np.log(k0), np.log(w0)], loss='soft_l1', f_scale=escala_um,
                             bounds=([np.log(1.0), np.log(0.2)], [np.log(500.0), np.log(6.0)]))      # k en 1/s, w en µm

    r = ajustar(datos)
    k, w = np.exp(r.x)
    rng = np.random.default_rng(semilla)
    unicos = np.unique(grupos)
    indices = {g: np.flatnonzero(grupos == g) for g in unicos}
    bk, bw = [], []
    for _ in range(n_boot if len(unicos) >= 3 else 0):
        sel = np.concatenate([indices[g] for g in rng.choice(unicos, len(unicos))])
        try:
            rb = ajustar(datos[sel])
            bk.append(np.exp(rb.x[0])), bw.append(np.exp(rb.x[1]))
        except Exception:
            pass
    bk, bw = np.array(bk), np.array(bw)
    # medio ancho del intervalo 16–84 %: como un desvío estándar, pero no lo arruina una réplica que diverge
    err = lambda v: float(0.5 * (np.percentile(v, 84) - np.percentile(v, 16))) if len(v) > 10 else np.nan
    res = avanzar(datos[:, 0], datos[:, 1], datos[:, 2], k, w) - datos[:, 3]
    return dict(k=float(k), w=float(w), err_k=err(bk), err_w=err(bw),
                u_max=float(k * w * np.exp(-0.5)), err_u_max=err(bk * bw * np.exp(-0.5)),
                k_w2=float(k * w ** 2), err_k_w2=err(bk * bw ** 2), n_intervalos=len(datos), n_patadas=len(unicos),
                residuo_um=float(1.4826 * np.median(np.abs(res - np.median(res)))))


def guardar_fuerza(nombre):
    """Escribe datos/<nombre>/seguida.csv, fuerza_intervalos.csv y patadas.csv (con el resultado).
    Devuelve (seguida, intervalos, patadas)."""
    a = atrapada(nombre)
    p0 = patadas(nombre, tabla=a)
    s = seguir(nombre, tabla=a)
    f = intervalos(nombre, seguida=s, tabla_patadas=p0)
    p = emparejar_cuaderno(resumen_patadas(nombre, seguida=s, tabla_patadas=p0), nombre)
    c = os.path.join(DATOS, nombre)
    a.to_csv(os.path.join(c, 'atrapada.csv'), index=False, float_format='%.5g')
    s.to_csv(os.path.join(c, 'seguida.csv'), index=False, float_format='%.5g')
    f.to_csv(os.path.join(c, 'fuerza_intervalos.csv'), index=False, float_format='%.5g')
    p.to_csv(os.path.join(c, 'patadas.csv'), index=False, float_format='%.5g')
    return s, f, p


# ---------------------------------------------------------------- radio de la partícula atrapada
def radio_aparente_atrapada(nombres, cuadros_min=100):
    """Radio aparente [µm] de las partículas que estuvieron en la trampa en una grabación, o en varias
    (una lista de nombres) si se sabe que es la misma partícula: se juntan los tramos de todas.

    radios.csv no sirve para la atrapada: `medir_radios.py` toma como borde el punto oscuro que deja el
    láser en el centro y da 0.4 a 0.7 µm. Acá se relee el perfil radial promedio (perfiles.csv) con la
    misma definición de borde, pero buscando el anillo oscuro de 8 px para afuera (igual que
    `potencia.radio_aparente`): el radio es donde el perfil, yendo hacia afuera desde el anillo, recupera
    la mitad de su profundidad.

    El seguimiento le da un número nuevo a la partícula cada vez que se corta (una patada que la saca,
    otra que entra), así que se mide cada tramo de al menos `cuadros_min` cuadros en la trampa.
    Devuelve (promedio pesado por cuadros, desvío entre tramos, cantidad de tramos).
    Es un radio APARENTE: incluye el anillo de difracción (unos 0.4 µm) y depende del foco."""
    radios, pesos = [], []
    for nombre in ([nombres] if isinstance(nombres, str) else nombres):
        c = os.path.join(DATOS, nombre)
        a = pd.read_csv(os.path.join(c, 'atrapada.csv'))
        perfiles = pd.read_csv(os.path.join(c, 'perfiles.csv'))
        cuadros = a[a.en_trampa.astype(str) == 'True'].groupby('particula').size()
        for pid, n in cuadros.items():
            col = str(int(pid))
            if n < cuadros_min or col not in perfiles.columns:
                continue
            s = np.convolve(perfiles[col].values, [0.25, 0.5, 0.25], mode='same')
            i = 8 + int(np.argmin(s[8:32]))
            fuera = np.flatnonzero(s[i:] >= s[i] / 2)
            if s[i] >= 0 or not len(fuera) or fuera[0] == 0:
                continue
            j = i + fuera[0]
            radios.append(perfiles.r_px.values[j - 1] + (s[i] / 2 - s[j - 1]) / (s[j] - s[j - 1]))
            pesos.append(n)
    radios, pesos = np.array(radios) * ESCALA_UM, np.array(pesos, float)
    medio = float(np.average(radios, weights=pesos))
    return medio, float(np.sqrt(np.average((radios - medio) ** 2, weights=pesos))), len(radios)
