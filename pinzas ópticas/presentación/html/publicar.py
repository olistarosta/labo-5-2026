"""Publica la presentación en internet (GitHub Pages): https://lennystratas.github.io/pinzas-opticas/

    python presentación/html/publicar.py ["mensaje del commit"]

Copia la carpeta que arma `armar_html.py` a la copia de trabajo del repositorio `lennystratas/pinzas-opticas`
(afuera de este repositorio y de OneDrive, por los videos), con el html como `index.html`, y la sube. GitHub tarda
alrededor de un minuto en mostrar los cambios.
"""
import datetime
import pathlib
import shutil
import subprocess
import sys

ORIGEN = pathlib.Path("C:/datos_pinzas/PINZAS ÓPTICAS - presentación")
DESTINO = pathlib.Path("C:/datos_pinzas/pinzas-opticas-web")
PAGINA = "PINZAS ÓPTICAS.html"
CARPETAS = ("codigo", "multimedia")
NO_INDEXAR = '<meta name="robots" content="noindex">'       # se abre con el link: no va a los buscadores


def git(*orden, leer=False):
    r = subprocess.run(["git", "-C", str(DESTINO), *orden], check=True, text=True, encoding="utf-8",
                       capture_output=leer)
    return r.stdout if leer else None


if not (DESTINO / ".git").is_dir():
    sys.exit(f"Falta la copia de trabajo: git clone https://github.com/lennystratas/pinzas-opticas \"{DESTINO}\"")

for nombre in CARPETAS:
    if (DESTINO / nombre).exists():
        shutil.rmtree(DESTINO / nombre)
    shutil.copytree(ORIGEN / nombre, DESTINO / nombre)
html = (ORIGEN / PAGINA).read_text(encoding="utf-8")
assert "<head>" in html
(DESTINO / "index.html").write_text(html.replace("<head>", "<head>\n" + NO_INDEXAR, 1), encoding="utf-8", newline="")
(DESTINO / ".nojekyll").write_text("", encoding="utf-8")     # que GitHub sirva los archivos tal cual

git("add", "-A")
if not git("status", "--porcelain", leer=True).strip():
    sys.exit("No hay cambios: lo publicado ya es esta versión.")
mensaje = sys.argv[1] if len(sys.argv) > 1 else f"Presentación al {datetime.datetime.now():%d/%m/%Y %H:%M}"
git("commit", "-q", "-m", mensaje)
git("push", "-q", "origin", "main")
print("Subida. En un minuto: https://lennystratas.github.io/pinzas-opticas/")
