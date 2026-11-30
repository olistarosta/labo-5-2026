"""Verosimilitud de la trayectoria de la partícula atrapada: browniano en el pozo contra browniano libre.

Lo usa `3 - potencial con barrido de potencias/verosimilitud de la trayectoria.ipynb`. Datos: los mismos tramos y posiciones que
`barrido de potencias.ipynb` (`3 - potencial con barrido de potencias/resultados/potencia_cuadros.csv`, columnas xc_um, yc_um; escalones 1 a 5; sin la
parábola de la deriva lenta).

Por tramo (grabación, escalón, eje):

1. POZO. Histograma de posiciones -> U(x) = -kT ln P(x) -> parábola U = κ_B (x - x0)²/2
   (`pinzas.trampa.ajuste_boltzmann`, bins de σ/5 entre ±5σ, como en `barrido de potencias.ipynb`). Es el pozo
   APARENTE: κ_B = kT / Var(x medida), sin restar ruido ni corregir la exposición, para que la
   distribución estacionaria del modelo sea el histograma que se ajustó.
2. PASO EN EL POZO (Ornstein-Uhlenbeck, solución exacta de γ dx = -κ (x - x0) dt + sqrt(2 γ kT) dW):
       x_{n+1} | x_n ~ N( x0 + (x_n - x0) a ,  (kT/κ) (1 - a²) ),   a = exp(-Δt/τ_c),  τ_c = γ/κ
3. PASO LIBRE (browniano sin pozo, D = kT/γ):
       x_{n+1} | x_n ~ N( x_n ,  2 D Δt )
   Δt es el tiempo real entre esos dos cuadros. γ es el medido con la partícula suelta (`barrido de potencias.ipynb`).
4. TRAYECTORIA. Los dos procesos son de Markov, así que
       ln L = sum_n ln p(x_{n+1} | x_n)      (condicionado en el primer punto en los dos modelos:
                                              el libre no tiene distribución estacionaria)
   y el cociente de verosimilitudes es Λ = ln L_pozo - ln L_libre.

Las p son DENSIDADES [1/µm]: ln L depende de la unidad, el cociente no.

Unidades: µm, s, pN/µm, pN·µm (kT), pN·s/µm (γ; 1 N·s/m = 1e6 pN·s/µm).
"""
import numpy as np
import pandas as pd

import potencia as po
from pinzas import trampa as _tr

LN10 = np.log(10.0)


def ln_normal(x, media, var):
    """ln de la densidad normal N(media, var) en x."""
    return -0.5 * np.log(2 * np.pi * var) - (x - media) ** 2 / (2 * var)


def pozo_boltzmann(x, T):
    """Ajuste de Boltzmann del histograma de x [µm] (ya centrada). Devuelve dict con kappa [pN/µm]
    (aparente, sin correcciones), x0 [µm], chi2_red y lo de `trampa.ajuste_boltzmann` en SI."""
    sd = np.std(x)
    bordes = np.mean(x) + sd * np.arange(-5, 5.0001, 0.2)
    cuentas, _ = np.histogram(x, bordes)
    bz = _tr.ajuste_boltzmann(bordes * 1e-6, cuentas, T, sheppard=False)
    return dict(kappa=bz['kappa_raw'] * 1e6, x0=bz['x0'] * 1e6, chi2_red=bz['chi2_red'], ajuste=bz)


def ln_p_pasos(t, x, kappa, x0, gamma, kT):
    """ln de la densidad de cada paso x_n -> x_{n+1} con los dos modelos.

    t [s], x [µm] (n puntos, sin NaN); kappa [pN/µm]; x0 [µm]; gamma [pN·s/µm]; kT [pN·µm].
    Devuelve DataFrame de n-1 filas: t_s (del punto de llegada), dt_s, x_ini_um, x_fin_um,
    media_pozo_um, sd_pozo_um, sd_libre_um, ln_p_pozo, ln_p_libre, z_pozo, z_libre
    (pasos normalizados: si el modelo es el correcto, z ~ N(0, 1))."""
    t, x = np.asarray(t, float), np.asarray(x, float)
    dt = np.diff(t)
    a = np.exp(-dt * kappa / gamma)
    media = x0 + (x[:-1] - x0) * a
    v_pozo = kT / kappa * (1 - a ** 2)
    v_libre = 2 * kT / gamma * dt
    return pd.DataFrame(dict(
        t_s=t[1:], dt_s=dt, x_ini_um=x[:-1], x_fin_um=x[1:],
        media_pozo_um=media, sd_pozo_um=np.sqrt(v_pozo), sd_libre_um=np.sqrt(v_libre),
        ln_p_pozo=ln_normal(x[1:], media, v_pozo), ln_p_libre=ln_normal(x[1:], x[:-1], v_libre),
        z_pozo=(x[1:] - media) / np.sqrt(v_pozo), z_libre=(x[1:] - x[:-1]) / np.sqrt(v_libre)))


def esperado_por_paso(kappa, gamma, kT, dt):
    """E[ln p_pozo - ln p_libre] por paso SI la partícula hace exactamente el browniano en el pozo
    (sin ruido de localización ni exposición). Con v = (kT/κ)(1 - a²), v_L = 2 D Δt y
    E[(x_{n+1} - x_n)²] = 2 (kT/κ)(1 - a):
        E[Λ_paso] = -½ ln(v / v_L) - ½ + (kT/κ)(1 - a) / v_L ."""
    kappa = np.asarray(kappa, float)
    a = np.exp(-dt * kappa / gamma)
    v = kT / kappa * (1 - a ** 2)
    vL = 2 * kT / gamma * dt
    return -0.5 * np.log(v / vL) - 0.5 + kT / kappa * (1 - a) / vL


def error_bloques(valores, n_bloques=12, n_boot=1000, rng=0):
    """Error de la media de una serie correlacionada: bootstrap de n_bloques bloques contiguos."""
    v = np.asarray(valores, float)
    b = np.array_split(v, n_bloques)
    s = np.array([bb.sum() for bb in b])
    n = np.array([len(bb) for bb in b])
    k = np.random.default_rng(rng).integers(0, n_bloques, (n_boot, n_bloques))
    return float(np.std(s[k].sum(1) / n[k].sum(1)))


def analizar(cuadros, gamma_SI, T, estimador='c'):
    """Todos los tramos atrapados (escalones 1 a po.N_ATRAPADA) de las dos grabaciones, por eje.

    gamma_SI [N·s/m]; T [K]. Devuelve (tramos, pasos):
      tramos: una fila por grabación, escalón y eje: potencia_mW, n_puntos, n_pasos, dt_s (mediana),
        kappa_B (pN/µm, aparente), x0_um, chi2_red_boltzmann, tau_c_s, D_um2_s, D_ajustado_um2_s
        (el que maximiza la verosimilitud del libre: media de Δx²/(2Δt)),
        lnL_pozo, lnL_libre, lnL_libre_D_ajustado, Lambda = lnL_pozo - lnL_libre,
        Lambda_D_ajustado, log10_cociente = Lambda / ln 10,
        Lambda_por_paso y su error (bootstrap por bloques), Lambda_por_paso_esperado (si el pozo
        es el modelo verdadero), frac_pasos_pozo (fracción de pasos más probables en el pozo),
        var_z_pozo, var_z_libre (varianza de los pasos normalizados; 1 si el modelo es correcto),
        rho1_z_pozo (correlación entre z_pozo consecutivos; 0 si el modelo es correcto).
      pasos: una fila por paso (lo de `ln_p_pasos` + grabacion, escalon, potencia_mW, eje).
    """
    kT = po.KT_PN_UM(T)
    gamma = gamma_SI * 1e6
    esc = po.escalones()
    filas, todos = [], []
    for g in po.BARRIDOS:
        d = cuadros[cuadros.grabacion == g]
        for _, e in esc[(esc.grabacion == g) & (esc.n <= po.N_ATRAPADA)].iterrows():
            m = ((d.t_s >= e.t_ini_usado_s) & (d.t_s < e.t_fin_usado_s)).values
            for eje in 'xy':
                t = d.t_s.values[m]
                x = d['%s%s_um' % (eje, estimador)].values[m]
                ok = np.isfinite(x)
                t, x = t[ok], po.quitar_tendencia(t[ok], x[ok])
                pz = pozo_boltzmann(x, T)
                p = ln_p_pasos(t, x, pz['kappa'], pz['x0'], gamma, kT)
                L = p.ln_p_pozo - p.ln_p_libre
                dx2 = np.diff(x) ** 2
                D_aj = float(np.mean(dx2 / (2 * p.dt_s)))
                lnL_aj = float(ln_normal(x[1:], x[:-1], 2 * D_aj * p.dt_s.values).sum())
                dtm = float(np.median(p.dt_s))
                fila = dict(grabacion=g, escalon=int(e.n), potencia_mW=e.potencia_mW, eje=eje,
                            n_puntos=len(x), n_pasos=len(p), dt_s=dtm,
                            kappa_B=pz['kappa'], x0_um=pz['x0'], chi2_red_boltzmann=pz['chi2_red'],
                            tau_c_s=gamma / pz['kappa'], D_um2_s=kT / gamma, D_ajustado_um2_s=D_aj,
                            lnL_pozo=p.ln_p_pozo.sum(), lnL_libre=p.ln_p_libre.sum(),
                            lnL_libre_D_ajustado=lnL_aj)
                fila['Lambda'] = fila['lnL_pozo'] - fila['lnL_libre']
                fila['Lambda_D_ajustado'] = fila['lnL_pozo'] - lnL_aj
                fila['log10_cociente'] = fila['Lambda'] / LN10
                fila['Lambda_por_paso'] = float(L.mean())
                fila['err_Lambda_por_paso'] = error_bloques(L.values)
                fila['Lambda_por_paso_esperado'] = float(esperado_por_paso(pz['kappa'], gamma, kT, dtm))
                fila['frac_pasos_pozo'] = float(np.mean(L > 0))
                fila['var_z_pozo'] = float(np.var(p.z_pozo))
                fila['var_z_libre'] = float(np.var(p.z_libre))
                fila['rho1_z_pozo'] = float(np.corrcoef(p.z_pozo[1:], p.z_pozo[:-1])[0, 1])
                filas.append(fila)
                p.insert(0, 'eje', eje)
                p.insert(0, 'potencia_mW', e.potencia_mW)
                p.insert(0, 'escalon', int(e.n))
                p.insert(0, 'grabacion', g)
                todos.append(p)
    return pd.DataFrame(filas), pd.concat(todos, ignore_index=True)


# ================================================================ máxima verosimilitud exacta
# La posición MEDIDA no es un Ornstein-Uhlenbeck: es el OU promediado durante la exposición W más
# ruido de localización blanco (varianza s2). Es gaussiana con covarianza (pinzas.trampa, Wong &
# Halvorsen 2006), con alpha = W/tau_c:
#     Cov(x_i, x_j) = v B(alpha) exp(-|t_i - t_j|/tau_c)          i != j   (vale si |t_i - t_j| >= W)
#     Var(x_i)      = v S(alpha) + s2
# (un ARMA(1,1) cuando el muestreo es regular). La verosimilitud exacta de toda la serie es la de
# esa normal multivariada; se calcula con la factorización de Cholesky (n ≈ 330: inmediato).
# La deriva lenta (polinomio de grado 2 en t, como en `barrido de potencias.ipynb`) entra como efecto fijo y se integra
# (REML): así no se lleva varianza de la señal, que era el sesgo de restarla antes (+4 a +10 % en κ
# a potencia baja, `barrido de potencias.ipynb` sección 5).
from pinzas.fisica import factor_blur_covarianza as _B, factor_blur_varianza as _S   # noqa: E402


def ln_L_serie(t, x, v, tau, W, s2, grado=2):
    """ln L restringida (REML) de la serie x [µm] en los tiempos t [s] para un OU de varianza
    v [µm²] y tiempo de relajación tau [s], promediado durante W [s], con ruido s2 [µm²] y un
    polinomio de grado `grado` en t como deriva (None: media cero, sin efecto fijo)."""
    t, x = np.asarray(t, float), np.asarray(x, float)
    a = W / tau
    vB, vS = v * float(_B(a)), v * float(_S(a))
    C = vB * np.exp(-np.abs(t[:, None] - t[None, :]) / tau)
    C[np.diag_indices_from(C)] = vS + s2
    try:
        Lc = np.linalg.cholesky(C)
    except np.linalg.LinAlgError:
        return -np.inf
    ldet = 2 * np.sum(np.log(np.diag(Lc)))
    if grado is None:
        r = np.linalg.solve(Lc, x)
        return -0.5 * (len(x) * np.log(2 * np.pi) + ldet + r @ r)
    u = (t - t.mean()) / (np.ptp(t) or 1.0)
    X = np.vander(u, grado + 1)
    Xw, xw = np.linalg.solve(Lc, X), np.linalg.solve(Lc, x)
    A = Xw.T @ Xw
    beta = np.linalg.solve(A, Xw.T @ xw)
    r = xw - Xw @ beta
    p = X.shape[1]
    return -0.5 * ((len(x) - p) * np.log(2 * np.pi) + ldet + np.linalg.slogdet(A)[1] + r @ r)


def _hessiano(f, q, h=1e-3):
    n = len(q)
    H = np.zeros((n, n))
    for i in range(n):
        for j in range(i, n):
            ei, ej = np.eye(n)[i] * h, np.eye(n)[j] * h
            H[i, j] = H[j, i] = (f(q + ei + ej) - f(q + ei - ej) - f(q - ei + ej) + f(q - ei - ej)) / (4 * h * h)
    return H


def ajustar_mv(t, x, W, s2, kT, gamma=None, grado=2, tau_lim=(1e-3, 30.0)):
    """Máxima verosimilitud (REML) de la serie medida de un eje.

    t [s], x [µm]; W exposición [s]; s2 varianza del ruido [µm²]; kT [pN·µm].
    gamma [pN·s/µm] o None: con gamma se fija tau = gamma/κ y el único parámetro es κ; sin gamma
    se ajustan κ y tau_c (y sale gamma = κ tau_c).
    Errores: inversa del hessiano de -ln L en (ln v, ln tau) (aproximación normal).
    Devuelve dict: kappa [pN/µm], err_kappa, tau_c_s, err_tau_c_s (log-simétrico -> se da el
    error relativo × valor), gamma [pN·s/µm], err_gamma, lnL, en_borde (tau en un límite)."""
    from scipy.optimize import minimize, minimize_scalar
    t, x = np.asarray(t, float), np.asarray(x, float)
    ok = np.isfinite(x)
    t, x = t[ok], x[ok]
    xd = po.quitar_tendencia(t, x, grado) if grado is not None else x - x.mean()
    v0 = max(xd.var() - s2, 0.1 * xd.var())
    lt0, lt1 = np.log(tau_lim[0]), np.log(tau_lim[1])
    if gamma is not None:
        f1 = lambda lv: -ln_L_serie(t, x, np.exp(lv), gamma * np.exp(lv) / kT, W, s2, grado)
        r = minimize_scalar(f1, bounds=(np.log(v0) - 3, np.log(v0) + 3), method='bounded',
                            options=dict(xatol=1e-6))
        lv = r.x
        h = _hessiano(lambda q: f1(q[0]), np.array([lv]))[0, 0]
        ev = 1 / np.sqrt(h) if h > 0 else np.nan
        v, tau = np.exp(lv), gamma * np.exp(lv) / kT
        return dict(kappa=kT / v, err_kappa=kT / v * ev, tau_c_s=tau, err_tau_c_s=tau * ev,
                    gamma=gamma, err_gamma=0.0, lnL=-r.fun, en_borde=False)
    f = lambda q: -ln_L_serie(t, x, np.exp(q[0]), np.exp(np.clip(q[1], lt0, lt1)), W, s2, grado)
    r1 = np.clip(np.mean(xd[1:] * xd[:-1]) / xd.var(), 0.05, 0.95)
    dt = float(np.median(np.diff(t)))
    mejor = None
    for lt in (np.log(-dt / np.log(r1)), np.log(dt / 3), np.log(3 * dt)):   # varios arranques
        r = minimize(f, [np.log(v0), np.clip(lt, lt0, lt1)], method='Nelder-Mead',
                     options=dict(xatol=1e-6, fatol=1e-8, maxiter=2000))
        if mejor is None or r.fun < mejor.fun:
            mejor = r
    lv, lt = mejor.x[0], float(np.clip(mejor.x[1], lt0, lt1))
    en_borde = (lt <= lt0 + 0.05) or (lt >= lt1 - 0.05)
    cov = np.full((2, 2), np.nan)
    if not en_borde:
        H = _hessiano(f, np.array([lv, lt]))
        try:
            cov = np.linalg.inv(H)
        except np.linalg.LinAlgError:
            pass
    v, tau = np.exp(lv), np.exp(lt)
    kappa = kT / v
    e_lv, e_lt = np.sqrt(cov[0, 0]), np.sqrt(cov[1, 1])
    e_lg = np.sqrt(cov[0, 0] + cov[1, 1] - 2 * cov[0, 1])            # ln γ = ln kT - ln v + ln tau
    return dict(kappa=kappa, err_kappa=kappa * e_lv, tau_c_s=tau, err_tau_c_s=tau * e_lt,
                gamma=kappa * tau, err_gamma=kappa * tau * e_lg, lnL=-mejor.fun, en_borde=bool(en_borde))


def tramos_medidos(cuadros, estimador='c'):
    """Los tramos atrapados como lista de dict(grabacion, escalon, potencia_mW, eje, t, x, dt)."""
    esc = po.escalones()
    out = []
    for g in po.BARRIDOS:
        d = cuadros[cuadros.grabacion == g]
        for _, e in esc[(esc.grabacion == g) & (esc.n <= po.N_ATRAPADA)].iterrows():
            m = ((d.t_s >= e.t_ini_usado_s) & (d.t_s < e.t_fin_usado_s)).values
            for eje in 'xy':
                t, x = d.t_s.values[m], d['%s%s_um' % (eje, estimador)].values[m]
                ok = np.isfinite(x)
                out.append(dict(grabacion=g, escalon=int(e.n), potencia_mW=e.potencia_mW, eje=eje,
                                t=t[ok], x=x[ok], dt=float(np.median(np.diff(t[ok])))))
    return out


def rigidez_mv(tramos, ruido, kT, gamma, W_rel=(0.0, 0.5, 1.0)):
    """`ajustar_mv` en cada tramo y exposición W = W_rel·dt, con κ y τ_c libres y con γ fijo.
    ruido: tabla potencia_ruido_pixel (se usa po.ruido_de_referencia). gamma [pN·s/µm].
    Devuelve una fila por tramo y W_rel: kappa, err_kappa, tau_c_s, err_tau_c_s, gamma_1e8
    (= κ τ_c en 1e-8 N·s/m), err_gamma_1e8, lnL, en_borde, kappa_gamma_fijo, err_kappa_gamma_fijo,
    lnL_gamma_fijo."""
    filas = []
    for tr in tramos:
        s2 = po.ruido_de_referencia(ruido, tr['grabacion'], tr['eje'])
        for wr in W_rel:
            a = ajustar_mv(tr['t'], tr['x'], wr * tr['dt'], s2, kT)
            b = ajustar_mv(tr['t'], tr['x'], wr * tr['dt'], s2, kT, gamma=gamma)
            filas.append(dict(grabacion=tr['grabacion'], escalon=tr['escalon'], potencia_mW=tr['potencia_mW'],
                              eje=tr['eje'], W_rel=wr, dt_s=tr['dt'], ruido_um2=s2,
                              kappa=a['kappa'], err_kappa=a['err_kappa'], tau_c_s=a['tau_c_s'],
                              err_tau_c_s=a['err_tau_c_s'], gamma_1e8=a['gamma'] * 100,
                              err_gamma_1e8=a['err_gamma'] * 100, lnL=a['lnL'], en_borde=a['en_borde'],
                              kappa_gamma_fijo=b['kappa'], err_kappa_gamma_fijo=b['err_kappa'],
                              lnL_gamma_fijo=b['lnL']))
    return pd.DataFrame(filas)


def perfil_exposicion(tramos, ruido, kT, gamma, W_rel, factor_gamma=1.0, factor_ruido=1.0):
    """ln L con γ fijo (= factor_gamma·gamma) y ruido × factor_ruido, para cada W = W_rel·dt,
    sumada sobre los tramos de cada grabación. Devuelve DataFrame grabacion, W_rel, lnL."""
    filas = []
    for tr in tramos:
        s2 = po.ruido_de_referencia(ruido, tr['grabacion'], tr['eje']) * factor_ruido
        for wr in W_rel:
            b = ajustar_mv(tr['t'], tr['x'], wr * tr['dt'], s2, kT, gamma=gamma * factor_gamma)
            filas.append(dict(grabacion=tr['grabacion'], W_rel=wr, lnL=b['lnL']))
    return pd.DataFrame(filas).groupby(['grabacion', 'W_rel'], as_index=False).lnL.sum()


def maximo_parabolico(w, lnL):
    """Máximo de ln L(w) por una parábola en los 5 puntos alrededor del máximo de la grilla.
    Devuelve (w_max, error con Δ ln L = 1/2, coeficientes de la parábola)."""
    w, y = np.asarray(w, float), np.asarray(lnL, float)
    i = int(np.argmax(y))
    j = slice(max(i - 2, 0), min(i + 3, len(w)))
    c = np.polyfit(w[j], y[j], 2)
    return -c[1] / (2 * c[0]), np.sqrt(-1 / (2 * c[0])), c


def validar_mv(casos, n_rep=40, semilla=3):
    """Series sintéticas (po.ou_sintetico) con ruido y exposición conocidos, ajustadas con
    `ajustar_mv` (κ y τ_c libres, y γ fijo en el verdadero). kT = 1 (solo importan los cocientes).
    casos: dicts con nombre, n, dt, tau_c, var, W, var_ruido y opcional deriva (amplitud [µm] de
    una senoide de 60 s de período y fase al azar). Devuelve una fila por caso: mediana y
    dispersión (0.74 × rango intercuartil) de κ/κ_verdadero y τ_c/τ_verdadero, desvío estándar del
    pull (κ - κ_v)/err_κ (1 si el error está bien), y lo mismo de κ con γ fijo."""
    rng = np.random.default_rng(semilla)
    iq = lambda z: 0.74 * np.subtract(*np.nanpercentile(z, [75, 25]))
    filas = []
    for c in casos:
        R = []
        for _ in range(n_rep):
            der = None
            if c.get('deriva'):
                A, ph = c['deriva'], rng.uniform(0, 2 * np.pi)
                der = lambda t, A=A, ph=ph: A * np.sin(2 * np.pi * t / 60 + ph)
            t, x = po.ou_sintetico(c['n'], c['dt'], c['tau_c'], c['var'], c['W'], c['var_ruido'], rng, der)
            kv = 1.0 / c['var']
            a = ajustar_mv(t, x, c['W'], c['var_ruido'], 1.0)
            b = ajustar_mv(t, x, c['W'], c['var_ruido'], 1.0, gamma=kv * c['tau_c'])
            R.append((a['kappa'] / kv, a['tau_c_s'] / c['tau_c'], (a['kappa'] - kv) / a['err_kappa'],
                      b['kappa'] / kv, (b['kappa'] - kv) / b['err_kappa']))
        R = np.array(R, float)
        filas.append(dict(caso=c['nombre'], kappa_mediana=np.median(R[:, 0]), kappa_dispersion=iq(R[:, 0]),
                          tau_mediana=np.median(R[:, 1]), tau_dispersion=iq(R[:, 1]),
                          pull_kappa_sd=np.nanstd(R[:, 2]),
                          kappa_gamma_fijo_mediana=np.median(R[:, 3]), kappa_gamma_fijo_dispersion=iq(R[:, 3]),
                          pull_kappa_gamma_fijo_sd=np.nanstd(R[:, 4])))
    return pd.DataFrame(filas)
