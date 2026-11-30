"""El análisis de imagen, filtro por filtro: el MISMO tramo de video después de cada paso.

Usa los bloques reales de la conversión (TouchDesigner/bloques/b1 … b7) con los parámetros con
que se convirtió BROWNIANO 2 (datos/BROWNIANO 2/parametros.json), sobre los TIFF originales.
Las trayectorias del último clip son las de datos/BROWNIANO 2/trayectorias.csv y los radios los
de datos/BROWNIANO 2/radios.csv (codigo/medir_radios.py).

El tramo y el recorte están elegidos para que las cuatro partículas que se ven estén solas todo
el tiempo (ninguna pegada a otra, ninguna marcada como colisión). La partícula 22, la que está
mejor en foco, es la de las ampliaciones.

  analisis_1_crudo         el cuadro como sale de la cámara
  analisis_3_fondo         canal verde, dividido por la mediana de 51 cuadros de todo el video
  analisis_4_pasabanda     pasabanda de Fourier (1.5 y 60 px): la imagen de trabajo
  analisis_5_anillo        la partícula 22 ampliada en la imagen de trabajo: un anillo oscuro. Abajo, el brillo a lo
                           largo de la línea que pasa por su centro
  analisis_5_realce        la misma partícula después del realce (z = realce / ruido): una sola montaña
  analisis_6_deteccion     el realce del campo entero, con un punto en cada cima que pasa el umbral: las
                           detecciones. El radio NO sale de acá
  analisis_7_centro        la partícula 22 ampliada: las direcciones del gradiente de brillo en el anillo (líneas), que
                           se cruzan en el centro (cruz), y el radio medido alrededor de él (círculo)
  analisis_8_trayectorias  las detecciones enlazadas (solo las que no chocan)

Salida: C:/datos_pinzas/PRESENTACION/<clip>.mp4 y recursos/portadas de video/<clip>.png
Uso (desde «pinzas ópticas/»):  python presentación/armado/pasos.py [clips…]
        python presentación/armado/pasos.py --prueba CARPETA   (tres cuadros de cada clip, en PNG, sin videos)
"""
import json
import os
import sys

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw
from scipy import ndimage

AQUI = os.path.dirname(os.path.abspath(__file__))
PINZAS = os.path.abspath(os.path.join(AQUI, "..", ".."))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(PINZAS, "TouchDesigner", "bloques"))
sys.path.insert(0, os.path.join(PINZAS, "codigo"))

import b2_fondo, b3_fourier, b5_realce, b6_deteccion, b7_localizacion   # noqa: E402
import clips as c                                                        # noqa: E402
from ver_video import orden_numerico                                     # noqa: E402

GRABACION = "BROWNIANO 2"
PRIMERO, CUANTOS = 1800, 240            # 24 s de video, que se pasan en 8 s (×3)
RECORTE = (240, 40, 880, 552)           # x0, y0, x1, y1 en px del sensor: 640 × 512
ZOOM = c.SAL[0] / (RECORTE[2] - RECORTE[0])
PARTICULA = 22                          # la de las ampliaciones
AMBAR = (244, 176, 58)                  # el punto de cada detección


class Tiffs:
    """Los cuadros de una grabación de ThorCam partida en varios TIFF, por número de cuadro."""

    def __init__(self, carpeta):
        nombres = sorted((f for f in os.listdir(carpeta) if f.lower().endswith((".tif", ".tiff"))), key=orden_numerico)
        self.archivos, self.desde = [], [0]
        for f in nombres:
            im = Image.open(os.path.join(carpeta, f))
            self.archivos.append(im)
            self.desde.append(self.desde[-1] + im.n_frames)

    def __len__(self):
        return self.desde[-1]

    def cuadro(self, i):
        k = int(np.searchsorted(self.desde, i, side="right") - 1)
        im = self.archivos[k]
        im.seek(i - self.desde[k])
        return np.asarray(im.convert("RGB"))


def gris(a):
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGB")


def a_clip(im):
    return im.crop(RECORTE).resize(c.SAL, Image.LANCZOS)


def px(x, y):
    return ((x - RECORTE[0]) * ZOOM, (y - RECORTE[1]) * ZOOM)


def barra(im, um=5, zoom=None, texto=None, arriba=False):
    d = ImageDraw.Draw(im, "RGBA")
    largo = um / c.UM_POR_PX * (zoom or ZOOM)
    y = 66 if arriba else c.SAL[1] - 34
    texto, f = texto or f"{um} µm", c.fuente(24)
    d.rectangle([20, y - 44, 40 + max(largo, d.textlength(texto, font=f)), y + 12], fill=(0, 0, 0, 120))
    d.line([(28, y), (28 + largo, y)], fill=(*c.CREMA, 245), width=3)
    d.text((28, y - 34), texto, font=f, fill=(*c.CREMA, 240))
    return im


def dibujar(im, formas):
    """Formas con bordes suaves sobre el clip. Cada una: ('circulo', x, y, r, color, ancho, alfa),
    ('punto', x, y, r, color, alfa), ('linea', [(x, y)…], color, ancho, alfa) o ('marco', x0, y0, x1, y1, color, ancho, alfa)."""
    S = 2
    capa = Image.new("RGBA", (c.SAL[0] * S, c.SAL[1] * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    for f in formas:
        if f[0] == "circulo":
            _, x, y, r, color, ancho, alfa = f
            d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], outline=(*color, alfa), width=int(round(ancho * S)))
        elif f[0] == "punto":
            _, x, y, r, color, alfa = f
            d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=(*color, alfa))
        elif f[0] == "linea":
            _, pts, color, ancho, alfa = f
            d.line([(x * S, y * S) for x, y in pts], fill=(*color, alfa), width=int(round(ancho * S)), joint="curve")
        elif f[0] == "marco":
            _, x0, y0, x1, y1, color, ancho, alfa = f
            d.rectangle([x0 * S, y0 * S, x1 * S, y1 * S], outline=(*color, alfa), width=int(round(ancho * S)))
    im = im.convert("RGBA")
    im.alpha_composite(capa.resize(c.SAL, Image.LANCZOS))
    return im


def panel(im, x, y, w, h):
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([x, y, x + w, y + h], fill=(14, 16, 20, 205))
    return im


def main():
    prueba = sys.argv[sys.argv.index("--prueba") + 1] if "--prueba" in sys.argv else None
    with open(os.path.join(PINZAS, "datos", GRABACION, "parametros.json"), encoding="utf-8") as f:
        par = json.load(f)["bloques"]
    tif = Tiffs(os.path.join(c.VISTAS, "..", "GRABACIONES", GRABACION))
    canal = lambda i: tif.cuadro(i)[..., 1].astype(np.float32)          # b1: canal verde
    print("fondo: mediana de", par["b2_fondo"]["Ncuadros"], "cuadros de", len(tif))
    fondo = b2_fondo.integrar(canal, len(tif), par["b2_fondo"]["Metodo"], int(par["b2_fondo"]["Ncuadros"]))
    tr = pd.read_csv(os.path.join(PINZAS, "datos", GRABACION, "trayectorias.csv"))
    tr = tr[(tr.cuadro >= PRIMERO) & (tr.cuadro < PRIMERO + CUANTOS)]
    por_cuadro = {k: v for k, v in tr.groupby("cuadro")}
    radios = pd.read_csv(os.path.join(PINZAS, "datos", GRABACION, "radios.csv")).set_index("particula").r_borde_px
    r_param = float(par["b5_realce"]["Radio"])

    nombres = ["1_crudo", "3_fondo", "4_pasabanda", "5_anillo", "5_realce", "6_deteccion", "7_centro", "8_trayectorias"]
    solo = [a for a in sys.argv[1:] if a in nombres] or nombres
    esc = {} if prueba else {n: c.Escritor("analisis_" + n, crf=30 if n == "3_fondo" else 25) for n in solo}
    hilos, cola_zoom = {}, []
    pz = tr[tr.particula == PARTICULA].set_index("cuadro")
    recta_x, recta_y = np.polyfit(pz.index, pz.x_px, 1), np.polyfit(pz.index, pz.y_px, 1)
    Z, LADO_Z = 12.0, (80, 64)                                          # la ampliación del centro: 80 × 64 px del sensor
    f_chica = c.fuente(28)

    ZA, LADO_A = 9.6, (100, 80)                                         # anillo y realce: 100 × 80 px del sensor alrededor de la partícula
    TIRA = 200                                                          # alto de la franja de abajo, con el corte de brillo

    cuales = (0, CUANTOS // 2, CUANTOS - 1) if prueba else range(CUANTOS)
    for k in range(CUANTOS):
        i = PRIMERO + k
        if prueba:                                                      # las trayectorias se acumulan igual
            if i in por_cuadro:
                for _, f in por_cuadro[i].iterrows():
                    if np.isfinite(f.x_px) and not f.colision:
                        hilos.setdefault(int(f.particula), []).append(px(f.x_px, f.y_px))
            if i in pz.index and np.isfinite(pz.x_px[i]):
                cola_zoom.append((pz.x_px[i] - np.polyval(recta_x, i), pz.y_px[i] - np.polyval(recta_y, i)))
            if k not in cuales:
                continue
        crudo = tif.cuadro(i)
        d = {"img": crudo[..., 1].astype(np.float32), "a_sensor": (1.0, 0.0, 0.0)}
        verde = d["img"]
        sin_fondo = np.where(fondo > 0, verde / np.where(fondo > 0, fondo, 1), 1.0).astype(np.float32)
        trabajo = b3_fourier.pasabanda(sin_fondo, float(par["b3_fourier"]["Chico"]), float(par["b3_fourier"]["Grande"]))
        d.update(img=trabajo, trabajo=trabajo)
        d = b5_realce.aplicar(d, par["b5_realce"], None)
        z = d["z"]
        d = b6_deteccion.aplicar(d, par["b6_deteccion"], None)
        d = b7_localizacion.aplicar(d, par["b7_localizacion"], None)
        cand = d["candidatos"]

        vista = lambda a: np.clip(0.5 + (a - 1.0) * 2.3, 0, 1)
        vista_z = lambda a: np.clip((a + 8) / 52.0, 0, 1)
        cuadros = {
            "1_crudo": a_clip(Image.fromarray(crudo)),
            "3_fondo": a_clip(gris(vista(sin_fondo))),
            "4_pasabanda": a_clip(gris(vista(trabajo))),
        }
        base = cuadros["4_pasabanda"]
        # la partícula de las ampliaciones: la ventana viaja con su deriva (una recta), así se la ve moverse
        cxz, cyz = np.polyval(recta_x, i), np.polyval(recta_y, i)
        mx, my = px(cxz, cyz)
        # la ventana ampliada: la partícula queda en el medio de lo que no tapa la franja de abajo
        ax0, ay0 = int(round(cxz - LADO_A[0] / 2)), int(round(cyz - (c.SAL[1] - TIRA) / 2 / ZA))
        yc = float(pz.y_px[i]) if i in pz.index and np.isfinite(pz.y_px[i]) else cyz       # la fila del corte: por el centro medido
        marco = ("marco", *px(ax0, ay0), *px(ax0 + LADO_A[0], ay0 + LADO_A[1]), c.CREMA, 1.5, 150)

        # anillo y realce: la misma partícula ampliada, antes y después, con el corte de brillo por su centro
        for nombre, a, v, rango, rotulo in (("5_anillo", trabajo, vista, (0.88, 1.03), "brillo a lo largo de la línea"),
                                            ("5_realce", z, vista_z, (-8.0, 46.0), "altura del realce a lo largo de la línea")):
            rec = gris(v(a[ay0:ay0 + LADO_A[1], ax0:ax0 + LADO_A[0]])).resize(c.SAL, Image.BICUBIC)
            rec = panel(rec.convert("RGBA"), 0, c.SAL[1] - TIRA, c.SAL[0], TIRA)
            yl = (yc - ay0 + 0.5) * ZA                                   # la línea del corte, por el centro de la partícula
            xs = np.linspace(ax0, ax0 + LADO_A[0] - 1, 400)
            q = np.mean([ndimage.map_coordinates(a, [np.full_like(xs, yc + dy), xs], order=1) for dy in (-1, 0, 1)], axis=0)
            pts = [((x - ax0 + 0.5) * ZA, c.SAL[1] - 24 - (TIRA - 84) * np.clip((u - rango[0]) / (rango[1] - rango[0]), 0, 1)) for x, u in zip(xs, q)]
            guiones = [("linea", [(x, yl), (x + 14, yl)], c.CREMA, 1.6, 190) for x in range(0, c.SAL[0], 30)]
            rec = dibujar(rec, guiones + [("linea", pts, c.CREMA, 3.2, 250)])
            ImageDraw.Draw(rec).text((24, c.SAL[1] - TIRA + 10), rotulo, font=f_chica, fill=(*c.CREMA, 240))
            cuadros[nombre] = barra(rec, 1, ZA, arriba=True)

        # detección: el realce del campo entero, con un punto en cada cima que pasa el umbral
        formas = [marco]
        for x, y, _ in cand:
            formas += [("punto", *px(x, y), 8.5, (20, 16, 8), 255), ("punto", *px(x, y), 6.0, AMBAR, 255)]
        cuadros["6_deteccion"] = dibujar(a_clip(gris(vista_z(z))), formas)

        # centro: la partícula ampliada hasta ver los píxeles, con su centro medido y su radio
        x0, y0 = int(round(cxz - LADO_Z[0] / 2)), int(round(cyz - LADO_Z[1] / 2))
        rec = gris(np.clip(0.5 + (trabajo[y0:y0 + LADO_Z[1], x0:x0 + LADO_Z[0]] - 1.0) * 3.4, 0, 1)).resize(c.SAL, Image.NEAREST)
        if not prueba and i in pz.index and np.isfinite(pz.x_px[i]):
            cola_zoom.append((pz.x_px[i] - cxz, pz.y_px[i] - cyz))
        cola = [((a + cxz - x0 + 0.5) * Z, (b + cyz - y0 + 0.5) * Z) for a, b in cola_zoom[-25:]]
        if cola:
            # el gradiente de brillo en 12 puntos del borde: cada uno marca una dirección, y todas pasan cerca del centro
            rp = float(radios.get(PARTICULA, r_param))
            suave = ndimage.gaussian_filter(trabajo[y0:y0 + LADO_Z[1], x0:x0 + LADO_Z[0]], 0.2 * r_param)
            gy, gx = np.gradient(suave)
            xc, yc2 = cola_zoom[-1][0] + cxz - x0, cola_zoom[-1][1] + cyz - y0          # el centro medido, en px del recorte
            lineas = []
            for ang in np.arange(12) * 2 * np.pi / 12:
                qx, qy = xc + 0.92 * rp * np.cos(ang), yc2 + 0.92 * rp * np.sin(ang)
                u, v = ndimage.map_coordinates(gx, [[qy], [qx]], order=1)[0], ndimage.map_coordinates(gy, [[qy], [qx]], order=1)[0]
                n = np.hypot(u, v)
                if n > 0:
                    s_ = -1.0 if u * (xc - qx) + v * (yc2 - qy) < 0 else 1.0                # hacia adentro
                    lineas.append(("linea", [((qx + 0.5) * Z, (qy + 0.5) * Z), ((qx + s_ * u / n * 1.15 * rp + 0.5) * Z, (qy + s_ * v / n * 1.15 * rp + 0.5) * Z)], c.CREMA, 1.4, 150))
            rec = dibujar(rec, lineas + [("circulo", *cola[-1], rp * Z, c.CREMA, 2.2, 210)])
        if cola:
            c.cruz(rec, *cola[-1], color=c.ROJO, r=34, hueco=0)
        cuadros["7_centro"] = barra(rec, 1, Z)

        # trayectorias: las que quedaron en el CSV, sin los cuadros marcados como colisión
        if not prueba and i in por_cuadro:
            for _, f in por_cuadro[i].iterrows():
                if np.isfinite(f.x_px) and not f.colision:
                    hilos.setdefault(int(f.particula), []).append(px(f.x_px, f.y_px))
        im8 = base.copy()
        for pid, h in hilos.items():
            im8 = c.trazo(im8, h, c.CREMA, 2.4)
        cuadros["8_trayectorias"] = im8

        for n in solo:
            im = cuadros[n] if n in ("5_anillo", "5_realce", "7_centro") else barra(cuadros[n].convert("RGB"))
            if prueba:
                os.makedirs(prueba, exist_ok=True)
                im.convert("RGB").save(os.path.join(prueba, "%s_%03d.png" % (n, k)))
                continue
            esc[n].cuadro(im)
            if k == (200 if n == "8_trayectorias" else 60):
                c.guardar_portada(im, "analisis_" + n)
        if k % 40 == 0 or prueba:
            print("cuadro", i, "candidatos", len(cand), flush=True)
    for e in esc.values():
        e.cerrar()


if __name__ == "__main__":
    main()
