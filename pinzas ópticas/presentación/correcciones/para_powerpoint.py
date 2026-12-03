"""La presentación en PowerPoint y en PDF, para llevar además de la página: parte del pptx corregido y lo adapta.

    python presentación/correcciones/para_powerpoint.py [corregida.pptx] [carpeta de salida]      (desde «pinzas ópticas/»)

Escribe «PINZAS ÓPTICAS.pptx» y «PINZAS ÓPTICAS.pdf» en la carpeta de salida (por defecto, presentación/).
Qué cambia respecto del pptx corregido, que es el de Drive:
  - las imágenes que se rehicieron después de subirlas a Drive (vistas del laboratorio, figuras): van las de ahora
    (html/imagenes_rehechas.json, lo mismo que hace la página);
  - los videos: en Drive son una imagen fija; acá va el video, que arranca solo cuando aparece y se repite;
  - la letra Play de los títulos, incrustada: sin eso PowerPoint pone Arial en una computadora que no la tiene;
  - un fundido entre diapositivas.
Las apariciones por clic son las del pptx corregido. Lo que la página tiene y acá no: la microesfera que guía, los
recorridos de la cámara por el laboratorio y los caminos que se dibujan en el cierre.
En el PDF cada diapositiva va completa (con todos sus bloques a la vista) y los videos, como su tapa.

La parte de PowerPoint (videos, letra, PDF) la hace para_powerpoint.ps1 manejando PowerPoint: hace falta tenerlo
instalado, y pwsh (PowerShell 7). Necesita PYLIB, como corregir.py (ver LEEME.md).
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
PRES = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(PRES, "html"))
import herramientas as H                    # noqa: E402
import armar_html as A                      # noqa: E402   (las tapas de los videos y las imágenes rehechas)

ENTRADA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PRES, "PINZAS ÓPTICAS - FINAL 2 corregida.pptx")
SALIDA = sys.argv[2] if len(sys.argv) > 2 else PRES
NOMBRE = "PINZAS ÓPTICAS"
TIPOS = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png"}

pres = H.Presentation(ENTRADA)

# ------------------------------------------------------------------------------------------- imágenes rehechas
rehechas = 0
for parte in pres.part.package.iter_parts():
    if not parte.content_type.startswith("image/"):
        continue
    archivo = A.HUELLAS.get(hashlib.sha1(parte.blob).hexdigest())
    if not archivo:
        continue
    ruta = os.path.join(PRES, *archivo.split("/"))
    if TIPOS.get(os.path.splitext(ruta)[1].lower()) != parte.content_type:
        sys.exit("La imagen rehecha %s no es del mismo tipo que la del pptx (%s)" % (archivo, parte.content_type))
    parte._blob = open(ruta, "rb").read()
    rehechas += 1

# ------------------------------------------------------------------------------------------- videos
# Cada imagen que es la tapa de un video queda con un nombre que la señala; el video lo pone PowerPoint.
tapas = A.tapas_de_videos()
videos = []
for n, diapositiva in enumerate(pres.slides, 1):
    for forma in diapositiva.shapes:
        if not hasattr(forma, "image"):
            continue
        video = A.video_de(forma.image.blob, tapas)
        if video:
            forma.name = "VIDEO %d %s" % (len(videos) + 1, video)
            videos.append({"diapositiva": n, "forma": forma.name,
                           "video": os.path.abspath(os.path.join(A.CLIPS, video + ".mp4")),
                           "tapa": os.path.abspath(os.path.join(A.TAPAS, video + ".jpg"))})

# ------------------------------------------------------------------------------------------- PowerPoint
# Las letras que incrusta Drive (Play, Cambria Math) PowerPoint no las sabe leer y las deja como están: se sacan, para
# que al guardar incruste él las suyas (la Play, de html/fuentes/; para_powerpoint.ps1 se la carga).
raiz = pres.part._element
for lista in raiz.findall(H.q("p:embeddedFontLst")):
    for e in lista.iter():
        rid = e.get(H.q("r:id"))
        if rid:
            pres.part.drop_rel(rid)
    raiz.remove(lista)
raiz.attrib.pop("saveSubsetFonts", None)                     # enteras, no solo los caracteres usados
with tempfile.TemporaryDirectory() as tmp:                   # nombres sin acentos: se le pasan a PowerShell
    previo, lista = os.path.join(tmp, "previo.pptx"), os.path.join(tmp, "videos.json")
    pres.save(previo)
    json.dump({"videos": videos, "letras": [os.path.join(PRES, "html", "fuentes", f) for f in ("Play-Regular.ttf", "Play-Bold.ttf")]},
              open(lista, "w", encoding="utf-8"), ensure_ascii=True)
    pptx, pdf = os.path.join(tmp, "salida.pptx"), os.path.join(tmp, "salida.pdf")
    subprocess.run(["pwsh", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(AQUI, "para_powerpoint.ps1"),
                    previo, lista, pptx, pdf], check=True)
    os.makedirs(SALIDA, exist_ok=True)
    shutil.copyfile(pptx, os.path.join(SALIDA, NOMBRE + ".pptx"))
    shutil.copyfile(pdf, os.path.join(SALIDA, NOMBRE + ".pdf"))
print("escritos %s.pptx y .pdf en %s · %d imágenes rehechas, %d videos" % (NOMBRE, SALIDA, rehechas, len(videos)))
