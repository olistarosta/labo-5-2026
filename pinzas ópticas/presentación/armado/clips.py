"""Clips cortos para la presentación, a partir de los MP4 de C:/datos_pinzas/VISTAS.

Cada clip es un recorte del video real con tres cambios de presentación (ninguno toca los datos):
  - se muestra el canal verde en grises, dividido por la iluminación (como B2_FONDO), y el rojo
    que sobra (el láser) pintado en rojo;
  - se dibuja encima la trayectoria MEDIDA de una partícula (datos/<grabación>/*.csv);
  - se acelera o se frena, y se anota cuánto.

Salida: C:/datos_pinzas/PRESENTACION/<clip>.mp4  (los videos no van al repo)
        presentación/recursos/portadas de video/<clip>.png  (el cuadro que se ve antes de dar play)

Uso (desde «pinzas ópticas/»):  python presentación/armado/clips.py [browniano atrapada patadas barrido]
Necesita numpy, scipy, pandas, Pillow y ffmpeg en el PATH.
"""
import os
import subprocess
import sys

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter

AQUI = os.path.dirname(os.path.abspath(__file__))
PINZAS = os.path.abspath(os.path.join(AQUI, "..", ".."))
VISTAS = os.path.join(os.environ.get("PINZAS_DATOS", "C:/datos_pinzas"), "VISTAS")
SALIDA = os.path.join(os.environ.get("PINZAS_DATOS", "C:/datos_pinzas"), "PRESENTACION")
PORTADAS = os.path.join(AQUI, "..", "recursos", "portadas de video")
UM_POR_PX = 0.09461
ANCHO, ALTO = 1280, 1024
SAL = (960, 768)                       # 5:4, como el sensor
CREMA = (236, 231, 221)
ROJO = (229, 68, 46)
FUENTE = "C:/Windows/Fonts/SitkaVF.ttf"       # la misma familia que las diapositivas


def fuente(tam, peso="Regular"):
    f = ImageFont.truetype(FUENTE, tam)
    try:
        f.set_variation_by_name("Text Semibold" if peso == "SemiBold" else "Text")
    except Exception:
        pass
    return f


def leer(video, primero, cuantos, cada=1):
    """Cuadros primero, primero+cada, ... del MP4 como arreglos (alto, ancho, 3) uint8."""
    fps = 0
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=r_frame_rate", "-of", "csv=p=0", video], capture_output=True, text=True)
    a, b = out.stdout.strip().split("/")
    fps = float(a) / float(b)
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{(primero + 0.25) / fps:.4f}", "-i", video,
           "-vf", f"select='not(mod(n\\,{cada}))'", "-fps_mode", "passthrough", "-frames:v", str(cuantos),
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = ANCHO * ALTO * 3
    while True:
        buf = p.stdout.read(n)
        if len(buf) < n:
            break
        yield np.frombuffer(buf, np.uint8).reshape(ALTO, ANCHO, 3)
    p.wait()


class Escritor:
    def __init__(self, nombre, fps=30, crf=25):
        os.makedirs(SALIDA, exist_ok=True)
        self.ruta = os.path.join(SALIDA, nombre + ".mp4")
        self.p = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{SAL[0]}x{SAL[1]}",
             "-r", str(fps), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", str(crf),
             "-preset", "slow", "-movflags", "+faststart", self.ruta], stdin=subprocess.PIPE)

    def cuadro(self, im):
        self.p.stdin.write(np.asarray(im.convert("RGB")).tobytes())

    def cerrar(self):
        self.p.stdin.close()
        self.p.wait()
        print("escrito", self.ruta, f"({os.path.getsize(self.ruta) / 1e6:.1f} MB)")


def iluminacion(video, primero, ultimo):
    """Fondo del canal verde y cociente rojo/verde típico, de 15 cuadros repartidos en el tramo."""
    paso = max(1, (ultimo - primero) // 15)
    cu = [c.astype(np.float32) for c in leer(video, primero, 15, paso)]
    verde = np.median([c[..., 1] for c in cu], axis=0)
    fondo = gaussian_filter(verde, 45)
    rg = float(np.median([np.median(c[..., 0] / np.maximum(c[..., 1], 1)) for c in cu]))
    return fondo, rg


def revelar(cuadro, fondo, rg):
    """Cuadro de la cámara -> (gris, laser), los dos en 0..1 a resolución completa."""
    c = cuadro.astype(np.float32)
    rel = gaussian_filter(c[..., 1], 1.1) / fondo         # 1 = fondo; el borde de la partícula ~0.85
    gris = np.clip(0.34 + (rel - 1.0) * 2.0, 0, 1)        # suavizado de 1 px: saca el grano del sensor
    laser = np.clip((c[..., 0] - 1.25 * rg * c[..., 1] - 6) / 110.0, 0, 1)
    return gris, laser


def recortar(gris, laser, cx, cy, zoom):
    """Recorte centrado en (cx, cy) px del sensor, con precisión por debajo del píxel."""
    w, h = SAL[0] / zoom, SAL[1] / zoom
    af = (1 / zoom, 0, cx - w / 2, 0, 1 / zoom, cy - h / 2)
    g = Image.fromarray((gris * 255).astype(np.uint8)).transform(SAL, Image.AFFINE, af, Image.BICUBIC)
    l = Image.fromarray((laser * 255).astype(np.uint8)).transform(SAL, Image.AFFINE, af, Image.BICUBIC)
    g = np.asarray(g, np.float32) / 255
    l = gaussian_filter(np.asarray(l, np.float32) / 255, 1.2 * zoom / 2)
    rgb = np.stack([g + l * 1.0, g * (1 - 0.55 * l) + l * 0.10, g * (1 - 0.6 * l) + l * 0.07], -1)
    return Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8))


def trazo(im, puntos, color, ancho=2.0, cola=None):
    """Trayectoria con el final más marcado. puntos: lista de (x, y) en px del clip."""
    S = 2
    capa = Image.new("RGBA", (SAL[0] * S, SAL[1] * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    pts = [(x * S, y * S) for x, y in puntos if np.isfinite(x) and np.isfinite(y)]
    n = len(pts)
    if n > 1:
        cola = cola or n
        for i in range(max(1, n - cola), n):
            edad = (n - 1 - i) / cola
            alfa = int(255 * (0.13 + 0.82 * (1 - edad) ** 2.2))
            d.line([pts[i - 1], pts[i]], fill=(*color, alfa), width=int(round(ancho * S)))
    capa = capa.resize(SAL, Image.LANCZOS)
    im = im.convert("RGBA")
    im.alpha_composite(capa)
    return im


def cruz(im, x, y, color=ROJO, r=13, hueco=5):
    d = ImageDraw.Draw(im, "RGBA")
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        d.line([(x + dx * hueco, y + dy * hueco), (x + dx * r, y + dy * r)], fill=(*color, 230), width=2)
    return im


def anillo(im, x, y, r, color=CREMA):
    S = 2
    capa = Image.new("RGBA", (SAL[0] * S, SAL[1] * S), (0, 0, 0, 0))
    ImageDraw.Draw(capa).ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S],
                                 outline=(*color, 210), width=3)
    im = im.convert("RGBA")
    im.alpha_composite(capa.resize(SAL, Image.LANCZOS))
    return im


def rotulos(im, zoom, izq, der=None, der_color=CREMA, barra_um=5):
    d = ImageDraw.Draw(im, "RGBA")
    f = fuente(24, "SemiLight")
    d.text((28, 22), izq, font=f, fill=(*CREMA, 235))
    if der:
        fb = fuente(28, "SemiBold")
        w = d.textlength(der, font=fb)
        d.text((SAL[0] - 28 - w, 18), der, font=fb, fill=(*der_color, 245))
    largo = barra_um / UM_POR_PX * zoom
    y = SAL[1] - 34
    d.line([(28, y), (28 + largo, y)], fill=(*CREMA, 240), width=3)
    d.text((28, y - 34), f"{barra_um} µm", font=f, fill=(*CREMA, 235))
    return im


def guardar_portada(im, nombre):
    os.makedirs(PORTADAS, exist_ok=True)
    im.convert("RGB").save(os.path.join(PORTADAS, nombre + ".png"))


# ------------------------------------------------------------------ los clips
def atrapada():
    """LASER 5, los primeros 120 s, campo amplio: las partículas libres se van con el líquido (cada una deja
    su trayectoria) y la atrapada se queda quieta bajo el láser."""
    nombre = "LASER 5"
    video = os.path.join(VISTAS, nombre + ".mp4")
    cat = pd.read_csv(os.path.join(PINZAS, "datos", "catalogo.csv")).set_index("grabacion").loc[nombre]
    lx, ly, fps = float(cat.laser_x_px), float(cat.laser_y_px), float(cat.fps)
    pot = pd.read_csv(os.path.join(PINZAS, "3 - potencial con barrido de potencias", "resultados", "ocho_escalones.csv"))
    pot = pot[(pot.grabacion == nombre) & (pot.eje == "x")].sort_values("escalon")          # potencia real de cada escalón de 30 s
    d = pd.read_csv(os.path.join(PINZAS, "datos", nombre, "trayectorias.csv"))
    a = pd.read_csv(os.path.join(PINZAS, "datos", nombre, "atrapada.csv"))
    d = d[~d.particula.isin(a.particula.dropna().unique()) & d.x_px.notna() & (d.colision == 0)]
    zoom, cada, primero, cuantos = 1.0, 5, 0, 315
    cx, cy = SAL[0] / 2 / zoom, min(max(ly, SAL[1] / 2 / zoom), ALTO - SAL[1] / 2 / zoom)       # la ventana, pegada al borde izquierdo del sensor
    ult = primero + cada * cuantos
    fondo, rg = iluminacion(video, primero, ult)
    por_cuadro = {c: g for c, g in d[d.cuadro <= ult].groupby("cuadro")}
    hilos = {}
    esc = Escritor("atrapada")
    S = 2
    for k, cu in enumerate(leer(video, primero, cuantos, cada)):
        c = primero + k * cada
        im = recortar(*revelar(cu, fondo, rg), cx, cy, zoom).convert("RGBA")
        for cc in range(c - cada + 1, c + 1):
            if cc in por_cuadro:
                for f in por_cuadro[cc].itertuples():
                    hilos.setdefault(f.particula, []).append((SAL[0] / 2 + (f.x_px - cx) * zoom, SAL[1] / 2 + (f.y_px - cy) * zoom))
        capa = Image.new("RGBA", (SAL[0] * S, SAL[1] * S), (0, 0, 0, 0))
        dc = ImageDraw.Draw(capa)
        for pts in hilos.values():                              # todas las trayectorias en una sola capa: más tenue lo más viejo
            n = len(pts)
            for i in range(1, n, 2):
                alfa = int(255 * (0.12 + 0.75 * (i / n) ** 2))
                dc.line([(pts[i - 1][0] * S, pts[i - 1][1] * S), (pts[i][0] * S, pts[i][1] * S)], fill=(*CREMA, alfa), width=3)
        im.alpha_composite(capa.resize(SAL, Image.LANCZOS))
        fila = pot[pot.escalon == int(c / fps // 30) + 1]
        im = rotulos(im.convert("RGB"), zoom, f"LASER 5  ·  ×{cada * 30 / fps:.0f}", "láser  ·  %.2f mW" % float(fila.potencia_mW.iloc[0]), CREMA, barra_um=10)
        esc.cuadro(im)
        if k == 290:
            guardar_portada(im, "atrapada")
    esc.cerrar()


def patadas():
    """BARRIDO 1: tres patadas seguidas en cámara lenta (vuelve, vuelve desde lejos, se escapa),
    con la trayectoria de la partícula respecto de la trampa."""
    nombre = "BARRIDO 1"
    video = os.path.join(VISTAS, nombre + ".mp4")
    lx, ly = 496.9, 477.2
    s = pd.read_csv(os.path.join(PINZAS, "datos", nombre, "seguida.csv")).set_index("cuadro")
    pt = pd.read_csv(os.path.join(PINZAS, "datos", nombre, "patadas.csv")).set_index("n")
    zoom = 1.6
    esc = Escritor("patadas")
    textos = {2: "se aparta 2.1 µm y vuelve", 12: "se aparta 3.1 µm y vuelve", 1: "se aparta 6.3 µm y se escapa"}
    for n in (2, 12, 1):
        c0 = int(pt.cuadro_ini[n])
        primero, cuantos = c0 - 14, 46
        fondo, rg = iluminacion(video, primero, primero + cuantos)
        pts = []
        for k, cu in enumerate(leer(video, primero, cuantos, 1)):
            c = primero + k
            im = recortar(*revelar(cu, fondo, rg), lx, ly, zoom)
            if c in s.index and np.isfinite(s.x_um[c]):
                pts.append((SAL[0] / 2 + s.x_um[c] / UM_POR_PX * zoom, SAL[1] / 2 + s.y_um[c] / UM_POR_PX * zoom))
            im = trazo(im, pts[-16:], CREMA, 2.6)
            im = cruz(im, SAL[0] / 2, SAL[1] / 2)
            im = rotulos(im, zoom, f"BARRIDO 1  ·  patada {n}  ·  ×0.3", textos[n] if c >= c0 else None)
            for _ in range(10):                # 10 cuadros de video por cuadro de cámara: 3 por segundo
                esc.cuadro(im)
            if n == 12 and c == c0 + 3:
                guardar_portada(im, "patadas")
    esc.cerrar()


def barrido():
    """BARRIDO POTENCIAS 8, acelerado: la potencia baja por escalones y, al apagar el láser, la partícula se va.
    Desde que se apaga se dibuja la trayectoria de ESA partícula (la 1 de trayectorias.csv). El clip termina a
    los 211 s: un segundo después llega otra partícula a la zona de la trampa."""
    nombre = "BARRIDO POTENCIAS 8"
    video = os.path.join(VISTAS, nombre + ".mp4")
    lx, ly = 472.0, 479.2
    fps = 13.752
    pot = pd.read_csv(os.path.join(PINZAS, "datos", "cuaderno", "potencias_cuaderno.csv"))
    pot = pot[pot.grabacion == nombre]
    c = pd.read_csv(os.path.join(PINZAS, "datos", nombre, "trayectorias.csv"))
    c = c[(c.particula == 1) & c.x_px.notna()].set_index("cuadro")
    zoom, cada, primero, cuantos = 3.0, 7, 0, 415
    fondo, rg = iluminacion(video, 0, 2400)
    esc = Escritor("barrido de potencia")
    pts = []
    for k, cu in enumerate(leer(video, primero, cuantos, cada)):
        cc = primero + k * cada
        t = cc / fps
        fila = pot[(pot.t_ini_s <= t) & (pot.t_fin_s > t)]
        p_mw = float(fila.potencia_mW.iloc[0]) if len(fila) else 0.0
        im = recortar(*revelar(cu, fondo, rg), lx, ly, zoom)
        if p_mw <= 0:
            for j in range(cc - cada + 1, cc + 1):
                if j in c.index:
                    pts.append((SAL[0] / 2 + (c.x_px[j] - lx) * zoom, SAL[1] / 2 + (c.y_px[j] - ly) * zoom))
            im = trazo(im, pts, CREMA, 2.4)
        im = cruz(im, SAL[0] / 2, SAL[1] / 2, r=24, hueco=15) if p_mw > 0 else im
        im = rotulos(im, zoom, f"BARRIDO POTENCIAS 8  ·  ×{cada * 30 / fps:.0f}",
                     f"láser  ·  {p_mw:.2f} mW" if p_mw > 0 else "láser apagado", CREMA, barra_um=2)
        esc.cuadro(im)
        if k == 400:
            guardar_portada(im, "barrido de potencia")
    esc.cerrar()


if __name__ == "__main__":
    cuales = sys.argv[1:] or ["atrapada", "patadas", "barrido"]
    for q in cuales:
        {"atrapada": atrapada, "patadas": patadas, "barrido": barrido}[q]()
