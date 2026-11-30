"""Texturas del laboratorio de Blender: lo que está escrito o se ve en una pantalla.

  pizarron.png   el pizarrón con la física de la charla, en tiza
  pantalla.png   el monitor: una ventana al estilo de ThorCam con un cuadro REAL de la cámara
                 (BARRIDO POTENCIAS 8) y, al lado, dos resultados del análisis
  etiqueta_*.png etiquetas de la heladera y de la caja de portaobjetos

Salida: recursos/laboratorio/texturas/
Uso (desde «pinzas ópticas/»):  python presentación/armado/texturas_laboratorio.py
Necesita Pillow, numpy, ffmpeg e Inkscape (para pasar a PNG las dos figuras de resultados).
"""
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
PINZAS = os.path.abspath(os.path.join(AQUI, "..", ".."))
TEX = os.path.join(AQUI, "..", "recursos", "laboratorio", "texturas")
VISTAS = os.path.join(os.environ.get("PINZAS_DATOS", "C:/datos_pinzas"), "VISTAS")
INKSCAPE = r"C:\Program Files\Inkscape\bin\inkscape.exe"
TIZA = "C:/Windows/Fonts/Inkfree.ttf"
UI = "C:/Windows/Fonts/segoeui.ttf"
UI_B = "C:/Windows/Fonts/segoeuib.ttf"


def fuente(ruta, tam):
    return ImageFont.truetype(ruta, tam)


# ------------------------------------------------------------------ pizarrón
def pizarron():
    W, H = 2700, 1800
    rng = np.random.default_rng(3)
    # pizarra verde oscuro, con el polvo de tiza de haber borrado muchas veces
    base = np.zeros((H, W, 3), np.float32) + np.array([28, 52, 44], np.float32)
    nube = rng.normal(0, 1, (H // 30, W // 30))
    nube = np.asarray(Image.fromarray(((nube - nube.min()) / np.ptp(nube) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    barrido = rng.normal(0, 1, (H // 6, W // 90))
    barrido = np.asarray(Image.fromarray(((barrido - barrido.min()) / np.ptp(barrido) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    base += (nube[..., None] - 0.5) * 16 + (barrido[..., None] - 0.5) * 9
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))

    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    BL, AM, RO = (238, 238, 230, 235), (244, 222, 130, 235), (240, 128, 112, 240)

    def t(xy, texto, tam, color=BL):
        d.text(xy, texto, font=fuente(TIZA, tam), fill=color)

    def linea(pts, color=BL, ancho=7):
        d.line(pts, fill=color, width=ancho, joint="curve")

    t((120, 70), "Pinzas ópticas", 150)
    linea([(120, 250), (930, 262)], BL, 6)
    # el haz enfocado y la partícula
    cx, cy = 430, 760
    for s in (-1, 1):
        pts = [(cx + s * (26 + 0.00135 * (y - cy) ** 2 * (1 if abs(y - cy) < 400 else 1)), y) for y in range(cy - 380, cy + 381, 20)]
        linea(pts, RO, 8)
    d.ellipse([cx + 22, cy - 20, cx + 150, cy + 108], outline=BL, width=7)
    linea([(cx + 86, cy + 44), (cx + 18, cy + 14)], AM, 7)
    linea([(cx + 18, cy + 14), (cx + 46, cy + 8)], AM, 7)
    linea([(cx + 18, cy + 14), (cx + 38, cy + 38)], AM, 7)
    t((cx + 170, cy - 30), "F = – κ x", 96, AM)
    t((cx - 300, cy - 420), "láser", 78, RO)
    t((cx - 250, cy - 10), "foco", 70)
    linea([(cx - 120, cy + 22), (cx - 24, cy + 6)], BL, 5)
    # el pozo
    x0, y0 = 1250, 520
    pts = [(x0 + k, y0 + 520 - 430 * np.exp(-((k - 400) / 150.0) ** 2) * -1 - 430) for k in range(0, 801, 12)]
    pts = [(x, y0 + 60 + 400 * (1 - np.exp(-((x - x0 - 400) / 170.0) ** 2)) * -1 + 400) for x, _ in pts]
    linea(pts, BL, 8)
    d.ellipse([x0 + 372, y0 + 398, x0 + 428, y0 + 454], outline=AM, width=7)
    t((x0 + 250, y0 - 60), "U(x)", 84)
    t((x0 + 520, y0 + 330), "½ κ x²", 84, AM)
    # browniano
    t((1250, 1000), "<Δr²> = 4 D τ", 120)
    t((1250, 1180), "D = k T / γ", 112)
    t((1250, 1360), "κ = k T / <x²>", 112, AM)
    camino = np.cumsum(rng.normal(0, 26, (150, 2)), axis=0) + np.array([420, 1420])
    linea([tuple(p) for p in camino], BL, 5)
    d.ellipse([camino[-1][0] - 22, camino[-1][1] - 22, camino[-1][0] + 22, camino[-1][1] + 22], outline=AM, width=6)
    t((150, 1620), "libre", 76)
    # ejes de un gráfico chico: MSD contra τ
    gx, gy = 2130, 1560
    linea([(gx, gy - 430), (gx, gy), (gx + 460, gy)], BL, 6)
    linea([(gx + 10, gy - 12), (gx + 430, gy - 380)], RO, 7)
    t((gx + 330, gy + 20), "τ", 84)
    t((gx - 160, gy - 480), "MSD", 70)

    # la tiza no es pareja: se le come un poco de trazo con ruido y se la desenfoca apenas
    a = np.asarray(capa, np.float32)
    grano = rng.uniform(0.55, 1.0, (H, W)).astype(np.float32)
    a[..., 3] *= grano
    capa = Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.3))
    im = im.convert("RGBA")
    im.alpha_composite(capa)
    im.convert("RGB").save(os.path.join(TEX, "pizarron.png"))


# ------------------------------------------------------------------ pantalla
def cuadro_real():
    ruta = os.path.join(TEX, "_cuadro.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "20", "-i", os.path.join(VISTAS, "BARRIDO POTENCIAS 8.mp4"),
                    "-frames:v", "1", ruta], check=True)
    im = Image.open(ruta).convert("RGB")
    os.remove(ruta)
    return im


def figura_png(rel, ancho):
    sal = os.path.join(TEX, "_fig.png")
    subprocess.run([INKSCAPE, os.path.join(PINZAS, rel), "--export-type=png", f"--export-filename={sal}", "-w", str(ancho)],
                   capture_output=True)
    im = Image.open(sal).convert("RGB")
    os.remove(sal)
    return im


def pantalla():
    W, H = 2560, 1440
    im = Image.new("RGB", (W, H), (58, 66, 78))
    d = ImageDraw.Draw(im)
    f, fb, fch = fuente(UI, 26), fuente(UI_B, 26), fuente(UI, 21)

    def ventana(x, y, w, h, titulo, oscura=True):
        fondo = (43, 43, 46) if oscura else (243, 243, 243)
        barra = (30, 30, 32) if oscura else (225, 225, 228)
        d.rectangle([x - 2, y - 2, x + w + 2, y + h + 2], fill=(20, 20, 22))
        d.rectangle([x, y, x + w, y + h], fill=fondo)
        d.rectangle([x, y, x + w, y + 46], fill=barra)
        d.text((x + 18, y + 7), titulo, font=f, fill=(225, 225, 225) if oscura else (40, 40, 40))
        for k, c in enumerate(((200, 200, 200), (200, 200, 200), (232, 80, 70))):
            d.rectangle([x + w - 46 - k * 54, y + 18, x + w - 26 - k * 54, y + 30], outline=c, width=2)

    # --- ventana de la cámara, al estilo de ThorCam: gris oscuro, barra de herramientas, imagen, panel
    x, y, w, h = 40, 40, 1560, 1320
    ventana(x, y, w, h, "ThorCam   —   BARRIDO POTENCIAS 8")
    d.rectangle([x, y + 46, x + w, y + 112], fill=(52, 52, 56))
    for k in range(11):                                         # botones de la barra
        bx = x + 18 + k * 62 + (26 if k > 3 else 0) + (26 if k > 7 else 0)
        d.rounded_rectangle([bx, y + 56, bx + 46, y + 102], 6, fill=(68, 68, 73))
        if k == 1:
            d.polygon([(bx + 16, y + 67), (bx + 16, y + 91), (bx + 36, y + 79)], fill=(110, 200, 120))
        elif k == 2:
            d.ellipse([bx + 13, y + 69, bx + 33, y + 89], fill=(226, 72, 60))
        else:
            d.rectangle([bx + 13, y + 69, bx + 33, y + 89], outline=(170, 170, 176), width=2)
    cuadro = cuadro_real()
    cw = 1140
    ch = int(cw * 1024 / 1280)
    brillante = Image.fromarray(np.clip(np.asarray(cuadro, np.float32) * 1.7, 0, 255).astype(np.uint8))   # como se ve en el monitor
    im.paste(brillante.resize((cw, ch), Image.LANCZOS), (x + 22, y + 134))
    d.rectangle([x + 22, y + 134, x + 22 + cw, y + 134 + ch], outline=(90, 90, 96), width=2)
    # panel de la derecha: ajustes e histograma
    px = x + 22 + cw + 24
    d.text((px, y + 134), "Camera Settings", font=fb, fill=(230, 230, 230))
    filas = [("Exposure", "30.5 ms"), ("Frame rate", "13.75 fps"), ("Gain", "1.0×"), ("ROI", "1280 × 1024"),
             ("Pixel clock", "30 MHz"), ("Color", "RGB 8 bit")]
    for k, (a, b) in enumerate(filas):
        yy = y + 190 + k * 62
        d.text((px, yy), a, font=fch, fill=(165, 165, 172))
        d.rounded_rectangle([px, yy + 28, px + 330, yy + 34], 3, fill=(72, 72, 78))
        d.rounded_rectangle([px, yy + 28, px + 60 + 40 * k, yy + 34], 3, fill=(80, 150, 230))
        d.text((px + 220, yy - 2), b, font=fch, fill=(225, 225, 225))
    d.text((px, y + 590), "Histogram", font=fb, fill=(230, 230, 230))
    hx, hy, hw, hh = px, y + 640, 340, 220
    d.rectangle([hx, hy, hx + hw, hy + hh], fill=(30, 30, 32), outline=(90, 90, 96))
    a = np.asarray(cuadro.resize((320, 256)), np.float32)
    for canal, color in ((1, (90, 210, 110)), (0, (226, 72, 60)), (2, (80, 150, 230))):
        hist, _ = np.histogram(a[..., canal], bins=hw // 2, range=(0, 255))
        hist = hist / hist.max() * (hh - 14)
        d.line([(hx + 2 * k, hy + hh - 4 - v) for k, v in enumerate(hist)], fill=color, width=2)
    d.text((px, y + 900), "Recording", font=fb, fill=(230, 230, 230))
    d.text((px, y + 946), "TIFF  ·  3322 frames", font=fch, fill=(165, 165, 172))
    d.text((px, y + 980), "C:\\datos_pinzas\\GRABACIONES", font=fch, fill=(165, 165, 172))
    d.rectangle([x, y + h - 44, x + w, y + h], fill=(30, 30, 32))
    d.text((x + 18, y + h - 38), "1280 × 1024      13.75 fps      Exposure 30.5 ms      94.61 nm/px", font=fch, fill=(190, 190, 196))

    # --- dos resultados del análisis, en ventanas claras
    for k, (rel, titulo) in enumerate((
            ("1 - movimiento browniano/figuras/todas las grabaciones/msd_promedio_12-11.svg", "Desplazamiento cuadrático medio"),
            ("3 - potencial con barrido de potencias/figuras/ocho barridos/rigidez_potencia_x.svg", "Rigidez contra potencia"))):
        fig = figura_png(rel, 840)
        vx, vy = 1650, 60 + k * 650
        ventana(vx, vy, fig.width + 30, fig.height + 76, titulo, oscura=False)
        im.paste(fig, (vx + 15, vy + 61))
    # barra de tareas
    d.rectangle([0, H - 56, W, H], fill=(28, 32, 40))
    for k in range(6):
        d.rounded_rectangle([24 + k * 62, H - 46, 68 + k * 62, H - 10], 8, fill=(70, 80, 96))
    im.save(os.path.join(TEX, "pantalla.png"))


# ------------------------------------------------------------------ etiquetas
def etiqueta(nombre, lineas, tam=(600, 300), color=(245, 245, 240)):
    im = Image.new("RGB", tam, color)
    d = ImageDraw.Draw(im)
    y = 30
    for texto, cuerpo, negrita in lineas:
        d.text((30, y), texto, font=fuente(UI_B if negrita else UI, cuerpo), fill=(25, 25, 30))
        y += int(cuerpo * 1.3)
    d.rectangle([4, 4, tam[0] - 5, tam[1] - 5], outline=(60, 60, 70), width=4)
    im.save(os.path.join(TEX, f"etiqueta_{nombre}.png"))


def main():
    os.makedirs(TEX, exist_ok=True)
    pizarron()
    pantalla()
    etiqueta("muestras", [("MUESTRAS", 92, True), ("microesferas de látex", 44, False), ("Labo 5 · pinzas ópticas", 40, False)])
    etiqueta("portaobjetos", [("PORTAOBJETOS", 70, True), ("76 × 26 mm   ·   50 u.", 42, False)], color=(232, 224, 205))
    print(sorted(os.listdir(TEX)))


if __name__ == "__main__":
    main()
