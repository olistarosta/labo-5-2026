"""Junta en un solo JSON las trayectorias medidas que usa la presentación.

Salida: presentación/recursos/datos/particula.json

  libre    partícula 1 de BROWNIANO 2 (sin láser), con y sin la deriva
  trampa   la partícula de BARRIDO POTENCIAS 8, un bloque por escalón de potencia
  suelta   la misma partícula después de apagar el láser
  patadas  la partícula de BARRIDO 1 alrededor de tres patadas (vuelve, vuelve de lejos, se escapa)

Todo en µm y segundos. Lo usan fondos_blender.py (el hilo), ventanas.py (las ventanitas de
seguimiento) y, más adelante, las animaciones de la versión HTML.

Uso (desde «pinzas ópticas/»):  python presentación/armado/datos_particula.py
"""
import json
import os

import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
PINZAS = os.path.abspath(os.path.join(AQUI, "..", ".."))
SALIDA = os.path.join(AQUI, "..", "recursos", "datos", "particula.json")


def lista(a, dec=4):
    return [None if not np.isfinite(v) else round(float(v), dec) for v in a]


def libre():
    d = pd.read_csv(os.path.join(PINZAS, "datos", "BROWNIANO 2", "trayectorias.csv"))
    p = d[d.particula == 1].sort_values("cuadro")
    t, x, y = p.t_s.to_numpy(), p.x_um.to_numpy(), p.y_um.to_numpy()
    # deriva: una recta por partícula, como en el análisis
    xs = x - np.polyval(np.polyfit(t, x, 1), t)
    ys = y - np.polyval(np.polyfit(t, y, 1), t)
    return {"grabacion": "BROWNIANO 2", "particula": 1, "t": lista(t, 3),
            "x": lista(x), "y": lista(y), "x_sin_deriva": lista(xs), "y_sin_deriva": lista(ys)}


def trampa_y_suelta():
    c = pd.read_csv(os.path.join(PINZAS, "3 - potencial con barrido de potencias", "resultados",
                                 "potencia_cuadros_19-11.csv"))
    c = c[c.grabacion == "BARRIDO POTENCIAS 8"]
    pot = pd.read_csv(os.path.join(PINZAS, "datos", "cuaderno", "potencias_cuaderno.csv"))
    pot = pot[pot.grabacion == "BARRIDO POTENCIAS 8"].set_index("n")
    escalones = []
    for n, e in c.groupby("escalon"):
        if pot.potencia_mW[n] <= 0:
            continue
        e = e[e.usable]
        escalones.append({"escalon": int(n), "potencia_mW": float(pot.potencia_mW[n]),
                          "t": lista(e.t_s, 3), "x": lista(e.xc_um), "y": lista(e.yc_um),
                          "desvio_x_um": round(float(e.xc_um.std()), 4)})
    s = c[c.escalon == c.escalon.max()]
    suelta = {"grabacion": "BARRIDO POTENCIAS 8", "t": lista(s.t_s, 3),
              "x": lista(s.xc_um), "y": lista(s.yc_um)}
    return {"grabacion": "BARRIDO POTENCIAS 8", "escalones": escalones}, suelta


def patadas():
    s = pd.read_csv(os.path.join(PINZAS, "datos", "BARRIDO 1", "seguida.csv"))
    p = pd.read_csv(os.path.join(PINZAS, "datos", "BARRIDO 1", "patadas.csv")).set_index("n")
    out = []
    for n in (2, 12, 1):
        t0 = p.t_ini_s[n]
        v = s[(s.t_s > t0 - 3) & (s.t_s < t0 + 4)]
        out.append({"grabacion": "BARRIDO 1", "n": int(n), "resultado": str(p.resultado[n]),
                    "apartamiento_um": round(float(p.xi_max_um[n]), 2), "t_patada": round(float(t0), 3),
                    "t": lista(v.t_s, 3), "x": lista(v.x_um), "y": lista(v.y_um)})
    return out


def main():
    tr, su = trampa_y_suelta()
    datos = {"libre": libre(), "trampa": tr, "suelta": su, "patadas": patadas()}
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False)
    print("escrito", os.path.normpath(SALIDA), f"({os.path.getsize(SALIDA) / 1e3:.0f} kB)")
    print("libre:", len(datos["libre"]["t"]), "cuadros;",
          "trampa:", [(e["potencia_mW"], len(e["t"]), e["desvio_x_um"]) for e in tr["escalones"]])
    print("patadas:", [(k["n"], k["resultado"], k["apartamiento_um"], len(k["t"])) for k in datos["patadas"]])


if __name__ == "__main__":
    main()
