"""Arma, con los renders del laboratorio, las dos versiones que usan las diapositivas.

Entrada:  recursos/laboratorio/crudo_<vista>.png   (laboratorio_blender.py --calidad final)
Salida:   recursos/laboratorio/lab_<vista>.jpg         el render entero y nítido: va donde la escena importa
                                                       (portada, separadores, montaje, muestra, radiografía)
          recursos/laboratorio/lab_<vista>_fondo.jpg   desenfocada y lavada hacia el papel: va detrás
                                                       del contenido, donde la escena no tiene que distraer

Uso (desde «pinzas ópticas/»):  python presentación/armado/laboratorio_revelado.py
"""
import glob
import os

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

AQUI = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.join(AQUI, "..", "recursos", "laboratorio")
PAPEL = np.array([233, 230, 224], np.float32) / 255       # el fondo de las diapositivas (E9E6E0)
DESENFOQUE = 1 / 30                                       # sigma de la gaussiana, en anchos de imagen: se reconocen las formas, no los detalles
LAVADO = 0.64                                             # cuánto se lleva hacia el papel (0 = nada, 1 = papel liso)


def guardar(im, nombre, calidad=90):
    Image.fromarray((np.clip(im, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(LAB, nombre), quality=calidad, subsampling=0)


def main():
    for ruta in sorted(glob.glob(os.path.join(LAB, "crudo_*.png"))):
        if ruta.endswith("_prueba.png"):
            continue
        nombre = os.path.basename(ruta)[len("crudo_"):-4]
        im = np.asarray(Image.open(ruta).convert("RGB"), np.float32) / 255
        h, w, _ = im.shape
        guardar(im, f"lab_{nombre}.jpg", 92)
        if w > h:                                                 # las vistas verticales no se usan de fondo
            borrosa = np.stack([gaussian_filter(im[..., k], w * DESENFOQUE, mode="nearest") for k in range(3)], -1)
            guardar(borrosa + (PAPEL - borrosa) * LAVADO, f"lab_{nombre}_fondo.jpg", 88)
        print("revelado", nombre)


if __name__ == "__main__":
    main()
