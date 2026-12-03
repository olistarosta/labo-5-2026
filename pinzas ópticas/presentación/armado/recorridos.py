"""Arma los videos de los recorridos de la cámara por el laboratorio, para pasar de una diapositiva a la siguiente.

Los cuadros los saca laboratorio_blender.py («-- recorrido <nombre>») a C:/datos_pinzas/PRESENTACION/recorridos/<nombre>/.
Acá se los termina para que el video empiece exactamente como el fondo de la diapositiva de la que sale y termine
exactamente como el de la diapositiva a la que llega:

  nítida   → nítida     el recorrido tal cual
  de fondo → nítida     empieza desenfocado y lavado, como los fondos (laboratorio_revelado.py), y se va aclarando
  nítida   → mitad      termina con la vista en la mitad derecha y el fondo de la diapositiva en la izquierda
                        (así es «El microscopio»: la foto de la columna a la derecha y el texto a la izquierda)
  mitad    → nítida     al revés: sale de «El microscopio» y la mitad izquierda se va aclarando hasta ser la vista

Además, los primeros y los últimos cuadros se funden con las imágenes de verdad (lab_<vista>.jpg), así el paso de la
imagen fija al video no se nota.

Salida: C:/datos_pinzas/PRESENTACION/recorrido_<nombre>.mp4 (1280 × 720, 30 cuadros por segundo). No van al repositorio.
Uso (desde «pinzas ópticas/»):  python presentación/armado/recorridos.py [nombre ...]
"""
import glob
import os
import subprocess
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

AQUI = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.join(AQUI, "..", "recursos", "laboratorio")
CLIPS = os.path.join(os.environ.get("PINZAS_DATOS", "C:/datos_pinzas"), "PRESENTACION")
ANCHO, ALTO, CUADROS_POR_S = 1280, 720, 30
PAPEL = np.array([233, 230, 224], np.float32) / 255
DESENFOQUE, LAVADO = 1 / 30, 0.64          # los de laboratorio_revelado.py
FUNDIDO = 4                                 # cuadros en los que la imagen fija se funde con el video, en cada punta

# nombre: de qué imagen sale y a cuál llega. «mitad»: la vista llega a la mitad derecha, sobre ese fondo.
RECORRIDOS = {
    "kit_a_preparacion":         dict(sale="lab_kit_lejos.jpg", llega="lab_preparacion.jpg"),
    "preparacion_a_microscopio": dict(sale="lab_preparacion.jpg", llega="lab_microscopio.jpg", mitad="lab_kit_lejos_fondo.jpg"),
    "kit_a_computadora":         dict(sale="lab_kit_lejos_fondo.jpg", llega="lab_computadora.jpg", sale_de_fondo=True),
    "microscopio_a_computadora": dict(sale="lab_microscopio.jpg", llega="lab_computadora.jpg", sale_de_mitad="lab_kit_lejos_fondo.jpg"),
    "kit_a_radiografia":         dict(sale="lab_kit_encendido.jpg", llega="lab_radiografia.jpg"),      # las carcasas se van volviendo transparentes
}


def imagen(nombre, tam=(ANCHO, ALTO)):
    return np.asarray(Image.open(os.path.join(LAB, nombre)).convert("RGB").resize(tam, Image.LANCZOS), np.float32) / 255


def suave(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def de_fondo(im, cuanto):
    """La imagen desenfocada y lavada hacia el papel, como los fondos; `cuanto` de 0 (nada) a 1 (como el fondo)."""
    if cuanto <= 0:
        return im
    borrosa = np.stack([gaussian_filter(im[..., k], ANCHO * DESENFOQUE * cuanto, mode="nearest") for k in range(3)], -1)
    return borrosa + (PAPEL - borrosa) * LAVADO * cuanto


def armar(nombre):
    r = RECORRIDOS[nombre]
    rutas = sorted(glob.glob(os.path.join(CLIPS, "recorridos", nombre, "c[0-9]*.png")))
    if len(rutas) < 2 * FUNDIDO + 2:
        print("faltan los cuadros de", nombre, "(los saca laboratorio_blender.py -- recorrido %s)" % nombre)
        return
    n = len(rutas)
    if "sale_de_mitad" in r:                                    # la primera: el fondo, con la vista en la mitad derecha
        primera = imagen(r["sale_de_mitad"])
        primera[:, ANCHO // 2:] = imagen(r["sale"], (ANCHO // 2, ALTO))
    else:
        primera = imagen(r["sale"])
    if "mitad" in r:                                            # la última: el fondo, con la vista en la mitad derecha
        ultima = imagen(r["mitad"])
        ultima[:, ANCHO // 2:] = imagen(r["llega"], (ANCHO // 2, ALTO))
    else:
        ultima = imagen(r["llega"])
    salida = os.path.join(CLIPS, "recorrido_%s.mp4" % nombre)
    ffmpeg = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (ANCHO, ALTO), "-r", str(CUADROS_POR_S), "-i", "-",
         "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p",
         "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart", salida],
        stdin=subprocess.PIPE)
    for k, ruta in enumerate(rutas):
        im = np.asarray(Image.open(ruta).convert("RGB"), np.float32) / 255
        u = k / (n - 1)
        if r.get("sale_de_fondo"):                              # sale desenfocado y lavado, y se aclara en la primera mitad
            im = de_fondo(im, 1 - suave(u / 0.5))
        if "mitad" in r:                                        # en el último tercio, la mitad izquierda pasa a ser el fondo
            q = suave((u - 0.62) / 0.38)
            im[:, :ANCHO // 2] += (ultima[:, :ANCHO // 2] - im[:, :ANCHO // 2]) * q
        if "sale_de_mitad" in r:                                # en el primer tercio, la mitad izquierda deja de ser el fondo
            q = 1 - suave(u / 0.38)
            im[:, :ANCHO // 2] += (primera[:, :ANCHO // 2] - im[:, :ANCHO // 2]) * q
        if k < FUNDIDO:                                         # las puntas, fundidas con las imágenes fijas
            im += (primera - im) * (1 - k / FUNDIDO)
        if n - 1 - k < FUNDIDO:
            im += (ultima - im) * (1 - (n - 1 - k) / FUNDIDO)
        ffmpeg.stdin.write((np.clip(im, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
    ffmpeg.stdin.close()
    ffmpeg.wait()
    print("escrito recorrido_%s.mp4: %d cuadros, %.1f s" % (nombre, n, n / CUADROS_POR_S))


if __name__ == "__main__":
    for nombre in (sys.argv[1:] or list(RECORRIDOS)):
        armar(nombre)
