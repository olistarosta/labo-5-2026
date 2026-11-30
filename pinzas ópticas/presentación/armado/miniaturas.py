"""Versiones livianas de las portadas de video, para que el pptx no pese de más.

  recursos/portadas de video/<clip>.jpg   la tapa de cada video (lo que se ve antes de dar play)

Uso (desde «pinzas ópticas/»):  python presentación/armado/miniaturas.py
"""
import glob
import os

from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
PORTADAS = os.path.join(AQUI, "..", "recursos", "portadas de video")

for ruta in sorted(glob.glob(os.path.join(PORTADAS, "*.png"))):
    nombre = os.path.basename(ruta)[:-4]
    im = Image.open(ruta).convert("RGB")
    im.save(os.path.join(PORTADAS, nombre + ".jpg"), quality=88)
print(len(glob.glob(os.path.join(PORTADAS, "*.jpg"))), "tapas")
