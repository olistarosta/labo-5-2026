"""Pasa el pptx de la presentación (el que se edita en Drive) a HTML, con sus videos, y arma la carpeta para llevar.

    python presentación/html/armar_html.py "ruta/PINZAS ÓPTICAS - FINAL.pptx" [carpeta de salida]

Cada diapositiva queda tal cual está en el pptx: cada forma (texto, imagen, tarjeta, línea) es un elemento con la misma
posición, tamaño, letra y color. Lo único que cambia son los videos: Drive los deja como una imagen fija, y acá se
reconocen por esa imagen (se compara con las tapas de recursos/portadas de video/) y se reemplazan por el video.
Y las imágenes rehechas (una vista del laboratorio, una figura): si en Drive sigue la anterior, acá va la nueva (imagenes_rehechas.json).

Tres cosas más salen del pptx corregido (correcciones/corregir.py):
  - las apariciones por clic: las animaciones de PowerPoint de cada diapositiva pasan a ser «pasos» (data-paso);
  - la matemática dentro de un renglón (los tramos en Cambria cursiva) se dibuja con LaTeX: mates_en_linea.json dice
    qué LaTeX es cada tramo, y lo dibuja correcciones/mates.js (MathJax; necesita bun y la variable MODULOS);
  - las ecuaciones sueltas (imágenes que se llaman «Ecuación …») van en SVG, de correcciones/ecuaciones/.

La salida es una carpeta que se abre con doble clic en «PINZAS ÓPTICAS.html» y no necesita internet ni instalar nada:

    PINZAS ÓPTICAS.html
    CÓMO USAR.txt          las teclas
    multimedia/imagenes/   las imágenes del pptx
    multimedia/videos/     los videos (de C:/datos_pinzas/PRESENTACION), y los recorridos de la cámara (recorrido_*.mp4)
    multimedia/fuentes/    la letra Play (la de los números grandes), copiada de fuentes/
    codigo/                presentacion.css, presentacion.js, mundo.js, guion.js (copiados de esta carpeta),
                           pasos_medidos.js (los pasos reales con que se mueve la partícula de la animación) y
                           caminos.js (las trayectorias medidas que se dibujan en vivo en el cierre)

Por defecto va a C:/datos_pinzas/PINZAS ÓPTICAS - presentación (afuera del repositorio: tiene videos).
Solo usa la biblioteca estándar de Python y Pillow (para reconocer los videos).
"""
import csv
import glob
import hashlib
import html
import json
import math
import os
import posixpath
import re
import shutil
import subprocess
import sys
import urllib.parse
import xml.etree.ElementTree as ET
import zipfile

AQUI = os.path.dirname(os.path.abspath(__file__))
PRESENTACION = os.path.dirname(AQUI)
PINZAS = os.path.dirname(PRESENTACION)
CLIPS = os.path.join(os.environ.get("PINZAS_DATOS", "C:/datos_pinzas"), "PRESENTACION")
TAPAS = os.path.join(PRESENTACION, "recursos", "portadas de video")
SALIDA = os.path.join(os.environ.get("PINZAS_DATOS", "C:/datos_pinzas"), "PINZAS ÓPTICAS - presentación")
GRABACION_CIERRE = "LASER 5"             # la grabación de la portada y el cierre (armado/tapas.py)
GRABACION_PASOS = "BROWNIANO 2"          # de dónde salen los pasos con que se mueve la partícula de la animación

A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
REL = "{http://schemas.openxmlformats.org/package/2006/relationships}"

PX = 96 / 914400            # píxeles por EMU: la diapositiva de 13.333 in mide 1280 px
PT = 96 / 72                # píxeles por punto
INTERLINEA = 1.2            # alto de un renglón a interlineado simple, en tamaños de letra (lo que usa PowerPoint)
# (con comillas simples: van dentro de un atributo style="…")
LETRAS = {"Arial": "Arial, 'Liberation Sans', Helvetica, sans-serif",
          "Cambria Math": "'Cambria Math', Cambria, 'STIX Two Math', 'DejaVu Serif', 'Times New Roman', serif",
          "Play": "Play, Arial, 'Liberation Sans', Helvetica, sans-serif"}


with open(os.path.join(AQUI, "imagenes_rehechas.json"), encoding="utf-8") as _f:
    HUELLAS = json.load(_f)["huellas"]

# --- matemática en línea: los tramos de texto en estas letras son fórmulas; EN_LINEA dice qué LaTeX es cada una
LETRAS_MATE = ("Cambria", "Cambria Math")
CORRECCIONES = os.path.join(PRESENTACION, "correcciones")
_ruta = os.path.join(AQUI, "mates_en_linea.json")
EN_LINEA = json.load(open(_ruta, encoding="utf-8")) if os.path.exists(_ruta) else {}
MATES = {}                  # LaTeX → número de la fórmula (se dibujan todas juntas al final)
SIN_LATEX = set()           # las fórmulas en línea que no están en EN_LINEA: quedan como texto en cursiva
CUERPO_MATE = 1.05          # cuánto más grande que el texto va la matemática en línea (la letra de LaTeX es más chica que Arial)


def vista_actual(datos):
    """Si la imagen es una de las que se rehicieron (imagenes_rehechas.json) tal como está en Drive, la que hay ahora en la presentación
    (la misma, o la nueva si se volvió a sacar); si no, la imagen como vino."""
    archivo = HUELLAS.get(hashlib.sha1(datos).hexdigest())
    ruta = os.path.join(PRESENTACION, *archivo.split("/")) if archivo else None
    if ruta and os.path.exists(ruta):
        with open(ruta, "rb") as f:
            return f.read()
    return datos


# ------------------------------------------------------------------------------------------------ el paquete
class Paquete:
    def __init__(self, ruta):
        self.zip = zipfile.ZipFile(ruta)
        self._xml, self._rels = {}, {}

    def xml(self, parte):
        if parte not in self._xml:
            self._xml[parte] = ET.fromstring(self.zip.read(parte))
        return self._xml[parte]

    def rels(self, parte):
        """{rId: (tipo, destino)} de una parte; el destino ya resuelto a su ruta dentro del paquete."""
        if parte not in self._rels:
            carpeta, nombre = posixpath.split(parte)
            ruta = posixpath.join(carpeta, "_rels", nombre + ".rels")
            d = {}
            if ruta in self.zip.namelist():
                for r in ET.fromstring(self.zip.read(ruta)).iter(REL + "Relationship"):
                    destino = r.get("Target")
                    if r.get("TargetMode") != "External":
                        destino = posixpath.normpath(posixpath.join(carpeta, destino))
                    d[r.get("Id")] = (r.get("Type").rsplit("/", 1)[-1], destino)
            self._rels[parte] = d
        return self._rels[parte]

    def relacionada(self, parte, tipo):
        return next((dest for t, dest in self.rels(parte).values() if t == tipo), None)


# ------------------------------------------------------------------------------------------------ colores
class Tema:
    def __init__(self, paquete, maestro):
        t = paquete.xml(paquete.relacionada(maestro, "theme"))
        self.colores = {}
        for c in t.find(".//" + A + "clrScheme"):
            hijo = c[0]
            self.colores[c.tag.replace(A, "")] = hijo.get("val") or hijo.get("lastClr")
        self.mapa = dict(paquete.xml(maestro).find(P + "clrMap").attrib)

    def color(self, contenedor):
        """El color (css) del solidFill que haya dentro de `contenedor`; None si no hay."""
        if contenedor is None:
            return None
        sf = contenedor.find(A + "solidFill")
        if sf is None or not len(sf):
            return None
        c = sf[0]
        if c.tag == A + "srgbClr":
            rgb = c.get("val")
        elif c.tag == A + "schemeClr":
            nombre = c.get("val")
            rgb = self.colores.get(self.mapa.get(nombre, nombre), "000000")
        else:
            return None
        alfa = c.find(A + "alpha")
        r, g, b = int(rgb[0:2], 16), int(rgb[2:4], 16), int(rgb[4:6], 16)
        if alfa is not None and int(alfa.get("val")) < 100000:
            return "rgba(%d,%d,%d,%.3g)" % (r, g, b, int(alfa.get("val")) / 100000)
        return "#" + rgb.lower()


def n(v):
    """Un número para css: sin ceros de más."""
    return ("%.2f" % v).rstrip("0").rstrip(".") or "0"


# ------------------------------------------------------------------------------------------------ texto
def primero_con_atributo(cadena, nombre):
    for e in cadena:
        if e is not None and e.get(nombre) is not None:
            return e.get(nombre)
    return None


def primero_con_hijo(cadena, *nombres):
    for e in cadena:
        if e is None:
            continue
        for nombre in nombres:
            h = e.find(A + nombre)
            if h is not None:
                return h
    return None


class Texto:
    """Convierte un txBody a HTML. `fuentes` son las listas de estilos de donde hereda (de la más cercana a la más
    lejana): la del marcador de posición del diseño, la del patrón y la de la presentación."""

    def __init__(self, tema, fuentes, numero_de_diapositiva):
        self.tema, self.fuentes, self.numero = tema, fuentes, numero_de_diapositiva

    def tramo(self, cadena_p, rpr, texto):
        cadena = [rpr] + [p.find(A + "defRPr") if p is not None else None for p in cadena_p[1:]]
        tam = int(primero_con_atributo(cadena, "sz") or 1800) / 100 * PT
        e = ["font-size:%spx" % n(tam)]
        color = next((c for c in (self.tema.color(x) for x in cadena) if c), None)
        if color:
            e.append("color:" + color)
        if primero_con_atributo(cadena, "b") == "1":
            e.append("font-weight:bold")
        if primero_con_atributo(cadena, "i") == "1":
            e.append("font-style:italic")
        if (primero_con_atributo(cadena, "u") or "none") != "none":
            e.append("text-decoration:underline")
        letra = primero_con_hijo(cadena, "latin")
        if letra is not None and letra.get("typeface") != "Arial":
            nombre = letra.get("typeface")
            e.append("font-family:" + LETRAS.get(nombre, "'%s', %s" % (nombre.replace("'", ""), LETRAS["Arial"])))
        linea = int(primero_con_atributo(cadena, "baseline") or 0)
        if linea:                              # subíndice o superíndice: más chico y corrido, sin cambiar el renglón
            e[0] = "font-size:%spx" % n(tam * 0.66)
            e.append("position:relative;top:%spx;line-height:0" % n(-linea / 100000 * tam))
        return tam, '<span style="%s">%s</span>' % (";".join(e), html.escape(texto))

    def es_mate(self, cadena_p, r):
        rpr = r.find(A + "rPr")
        letra = rpr.find(A + "latin") if rpr is not None else None
        return letra is not None and letra.get("typeface") in LETRAS_MATE

    def mate(self, cadena_p, grupo):
        """Un grupo de tramos seguidos que son una fórmula: si se sabe su LaTeX, un hueco que después se llena con el
        dibujo de MathJax; si no, los tramos tal cual (cursiva)."""
        textos = [("".join(t.text or "" for t in r.iter(A + "t")), int(r.find(A + "rPr").get("baseline") or 0)) for r in grupo]
        junto = "".join(t if not b else ("_{%s}" if b < 0 else "^{%s}") % t for t, b in textos)
        tex = EN_LINEA.get(junto.strip())
        comun = next((r for r, (_, b) in zip(grupo, textos) if not b), grupo[0])
        tam, _ = self.tramo(cadena_p, comun.find(A + "rPr"), "")
        if tex is None:
            SIN_LATEX.add(junto.strip())
            return tam, "".join(self.tramo(cadena_p, r.find(A + "rPr"), t)[1] for r, (t, _) in zip(grupo, textos))
        cadena = [comun.find(A + "rPr")] + [q.find(A + "defRPr") if q is not None else None for q in cadena_p[1:]]
        color = next((c for c in (self.tema.color(x) for x in cadena) if c), None)
        numero = MATES.setdefault(tex, len(MATES))
        antes, despues = (" " if junto[:1] == " " else ""), (" " if junto[-1:] == " " and len(junto) > 1 else "")
        return tam, '%s<span class="mate" style="font-size:%spx%s">\x01M%d\x01</span>%s' % (antes, n(tam * CUERPO_MATE), ";color:" + color if color else "", numero, despues)

    def parrafos(self, cuerpo, pasos=None):
        """`pasos`: {número de párrafo: paso en el que aparece}, para los párrafos que aparecen de a uno con cada clic."""
        fuentes = [cuerpo.find(A + "lstStyle")] + self.fuentes
        salida, cuenta = [], 0
        for indice, p in enumerate(cuerpo.findall(A + "p")):
            ppr = p.find(A + "pPr")
            nivel = int(ppr.get("lvl", 0)) if ppr is not None else 0
            cadena = [ppr] + [f.find(A + "lvl%dpPr" % (nivel + 1)) for f in fuentes if f is not None]
            trozos, tams = [], []
            hijos, k = list(p), 0
            while k < len(hijos):
                h = hijos[k]
                k += 1
                if h.tag == A + "r" and self.es_mate(cadena, h):
                    grupo = [h]
                    while k < len(hijos) and hijos[k].tag == A + "r" and self.es_mate(cadena, hijos[k]):
                        grupo.append(hijos[k])
                        k += 1
                    tam, s = self.mate(cadena, grupo)
                    trozos.append(s), tams.append(tam)
                elif h.tag == A + "r":
                    tam, s = self.tramo(cadena, h.find(A + "rPr"), "".join(t.text or "" for t in h.iter(A + "t")))
                    if any((t.text or "") for t in h.iter(A + "t")):
                        trozos.append(s), tams.append(tam)
                elif h.tag == A + "br":
                    trozos.append("<br>")
                elif h.tag == A + "fld":
                    texto = str(self.numero) if h.get("type") == "slidenum" else "".join(t.text or "" for t in h.iter(A + "t"))
                    tam, s = self.tramo(cadena, h.find(A + "rPr"), texto)
                    trozos.append(s), tams.append(tam)
            vacio = not tams
            if vacio:                          # un renglón en blanco: su alto lo da la letra de fin de párrafo
                tam, s = self.tramo(cadena, p.find(A + "endParaRPr"), "")
                tams, trozos = [tam], ["<br>"]
            e = ["font-size:%spx" % n(min(tams))]
            alineacion = {"ctr": "center", "r": "right", "just": "justify"}.get(primero_con_atributo(cadena, "algn"))
            if alineacion:
                e.append("text-align:" + alineacion)
            margen, sangria = int(primero_con_atributo(cadena, "marL") or 0) * PX, int(primero_con_atributo(cadena, "indent") or 0) * PX
            vinieta = primero_con_hijo(cadena, "buNone", "buChar", "buAutoNum")
            marca = ""
            if vinieta is not None and vinieta.tag != A + "buNone" and not vacio:
                if vinieta.tag == A + "buAutoNum":
                    cuenta += 1
                    numero = int(vinieta.get("startAt", 1)) + cuenta - 1
                    signo = {"arabicParenR": "%d)", "arabicPeriod": "%d."}.get(vinieta.get("type"), "%d.") % numero
                else:
                    signo = vinieta.get("char")
                tam_marca = primero_con_hijo(cadena, "buSzPts")
                tam_marca = int(tam_marca.get("val")) / 100 * PT if tam_marca is not None else max(tams)
                color = self.tema.color(primero_con_hijo(cadena, "buClr"))
                marca = '<span class="vin" style="width:%spx;font-size:%spx%s">%s</span>' % (
                    n(max(-sangria, 0)), n(tam_marca), ";color:" + color if color else "", html.escape(signo))
            else:
                cuenta = 0 if vinieta is None or vinieta.tag == A + "buNone" else cuenta
            if margen:
                e.append("margin-left:%spx" % n(margen))
            if sangria and (marca or vinieta is None or vinieta.tag == A + "buNone"):
                e.append("text-indent:%spx" % n(sangria))
            renglon = primero_con_hijo(cadena, "lnSpc")
            if renglon is not None and renglon.find(A + "spcPts") is not None:
                e.append("line-height:%spx" % n(int(renglon.find(A + "spcPts").get("val")) / 100 * PT))
            else:
                pct = int(renglon.find(A + "spcPct").get("val")) / 100000 if renglon is not None and renglon.find(A + "spcPct") is not None else 1.0
                e.append("line-height:%s" % n(pct * INTERLINEA))
            for etiqueta, propiedad in (("spcBef", "margin-top"), ("spcAft", "margin-bottom")):
                esp = primero_con_hijo(cadena, etiqueta)
                if esp is not None and esp.find(A + "spcPts") is not None and int(esp.find(A + "spcPts").get("val")):
                    e.append("%s:%spx" % (propiedad, n(int(esp.find(A + "spcPts").get("val")) / 100 * PT)))
            paso = ' data-paso="%d"' % pasos[indice] if pasos and indice in pasos else ""
            salida.append('<p%s style="%s">%s%s</p>' % (paso, ";".join(e), marca, "".join(trozos)))
        return "".join(salida)


# ------------------------------------------------------------------------------------------------ videos
def firma(imagen):
    """Una imagen reducida a 24 × 24 grises, sin su promedio y de norma 1: para comparar dos imágenes con un producto."""
    g = list(imagen.convert("L").resize((24, 24)).tobytes())
    m = sum(g) / len(g)
    g = [v - m for v in g]
    norma = math.sqrt(sum(v * v for v in g)) or 1.0
    return [v / norma for v in g]


def tapas_de_videos():
    """{nombre del video: firma de su tapa}, solo de los videos que existen."""
    from PIL import Image
    d = {}
    if os.path.isdir(TAPAS):
        for f in sorted(os.listdir(TAPAS)):
            nombre, ext = os.path.splitext(f)
            if ext.lower() == ".jpg" and os.path.exists(os.path.join(CLIPS, nombre + ".mp4")):
                d[nombre] = firma(Image.open(os.path.join(TAPAS, f)))
    return d


def video_de(datos_imagen, tapas):
    """El nombre del video cuya tapa es esta imagen, o None. Parecido mínimo 0.9 (de −1 a 1)."""
    import io
    from PIL import Image
    try:
        f = firma(Image.open(io.BytesIO(datos_imagen)))
    except Exception:
        return None
    mejor, parecido = None, 0.9
    for nombre, t in tapas.items():
        p = sum(a * b for a, b in zip(f, t))
        if p > parecido:
            mejor, parecido = nombre, p
    return mejor


# ------------------------------------------------------------------------------------------------ formas
class Diapositiva:
    def __init__(self, paquete, tema, parte, numero, presentacion, tapas, usados):
        self.paq, self.tema, self.parte, self.numero = paquete, tema, parte, numero
        self.raiz = paquete.xml(parte)
        self.diseno_parte = paquete.relacionada(parte, "slideLayout")
        self.diseno = paquete.xml(self.diseno_parte)
        self.maestro_parte = paquete.relacionada(self.diseno_parte, "slideMaster")
        self.maestro = paquete.xml(self.maestro_parte)
        self.presentacion, self.tapas, self.usados = presentacion, tapas, usados
        self.nombre_diseno = self.diseno.find(P + "cSld").get("name")
        self.titulo = ""
        self.videos = []
        # las apariciones por clic: cada grupo de la secuencia principal de animaciones es un paso
        self.pasos, self.pasos_parrafo = {}, {}
        tiempos = self.raiz.find(P + "timing")
        secuencia = tiempos.find(".//" + P + "cTn[@nodeType='mainSeq']") if tiempos is not None else None
        if secuencia is not None:
            for k, clic in enumerate(secuencia.find(P + "childTnLst"), 1):
                for objetivo in clic.iter(P + "spTgt"):
                    rango = objetivo.find(P + "txEl/" + P + "pRg")
                    if rango is not None:
                        for i in range(int(rango.get("st")), int(rango.get("end")) + 1):
                            self.pasos_parrafo.setdefault(objetivo.get("spid"), {}).setdefault(i, k)
                    else:
                        self.pasos.setdefault(objetivo.get("spid"), k)
        self.cuantos_pasos = max([0] + list(self.pasos.values()) + [k for d in self.pasos_parrafo.values() for k in d.values()])

    # --- de dónde hereda el texto de una forma
    def marcador(self, forma):
        ph = forma.find(".//" + P + "nvPr/" + P + "ph")
        if ph is None:
            return None, None
        tipo, idx = ph.get("type", "body"), ph.get("idx")
        for sp in self.diseno.iter(P + "sp"):
            q = sp.find(".//" + P + "nvPr/" + P + "ph")
            if q is not None and ((idx is not None and q.get("idx") == idx) or (idx is None and q.get("type", "body") == tipo and q.get("idx") is None)):
                return tipo, sp
        return tipo, None

    def fuentes(self, forma):
        tipo, en_diseno = self.marcador(forma)
        f = []
        if tipo is not None:
            if en_diseno is not None and en_diseno.find(P + "txBody") is not None:
                f.append(en_diseno.find(P + "txBody").find(A + "lstStyle"))
            estilos = self.maestro.find(P + "txStyles")
            if estilos is not None:
                f.append(estilos.find(P + {"title": "titleStyle", "ctrTitle": "titleStyle", "body": "bodyStyle"}.get(tipo, "otherStyle")))
        f.append(self.presentacion.find(P + "defaultTextStyle"))
        return [x for x in f if x is not None], tipo, en_diseno

    # --- geometría
    @staticmethod
    def caja(xfrm, marco=None):
        if xfrm is None:
            return None
        off, ext = xfrm.find(A + "off"), xfrm.find(A + "ext")
        x, y, w, h = int(off.get("x")), int(off.get("y")), int(ext.get("cx")), int(ext.get("cy"))
        if marco:                              # dentro de un grupo: de las coordenadas del grupo a las de la diapositiva
            gx, gy, gw, gh, cx, cy, cw, ch = marco
            sx, sy = (gw / cw if cw else 1), (gh / ch if ch else 1)
            x, y, w, h = gx + (x - cx) * sx, gy + (y - cy) * sy, w * sx, h * sy
        return x * PX, y * PX, w * PX, h * PX

    def estilo_de_forma(self, sppr):
        """Relleno, borde, sombra y forma de un spPr, en css."""
        e = []
        if sppr is None:
            return e
        relleno = self.tema.color(sppr)
        if relleno and sppr.find(A + "noFill") is None:
            e.append("background:" + relleno)
        ln = sppr.find(A + "ln")
        if ln is not None and ln.find(A + "noFill") is None and self.tema.color(ln):
            e.append("border:%spx solid %s" % (n(max(int(ln.get("w", 9525)) * PX, 1)), self.tema.color(ln)))
        geom = sppr.find(A + "prstGeom")
        if geom is not None and geom.get("prst") == "ellipse":
            e.append("border-radius:50%")
        sombra = sppr.find(".//" + A + "outerShdw")
        if sombra is not None:
            dist, ang = int(sombra.get("dist", 0)) * PX, int(sombra.get("dir", 0)) / 60000 * math.pi / 180
            c = self.tema.color(ET.fromstring('<x xmlns:a="%s"><a:solidFill>%s</a:solidFill></x>' % (A[1:-1], "".join(ET.tostring(h, encoding="unicode") for h in sombra))))
            e.append("box-shadow:%spx %spx %spx %s" % (n(dist * math.cos(ang)), n(dist * math.sin(ang)), n(int(sombra.get("blurRad", 0)) * PX), c or "rgba(0,0,0,.2)"))
        return e

    def forma(self, f, marco=None):
        etiqueta = f.tag.replace(P, "")
        if etiqueta == "grpSp":
            x = f.find(P + "grpSpPr/" + A + "xfrm")
            if x is None:
                return "".join(self.forma(h, marco) for h in f if h.tag in (P + "sp", P + "pic", P + "cxnSp", P + "grpSp"))
            off, ext, cho, che = (x.find(A + t) for t in ("off", "ext", "chOff", "chExt"))
            g = [int(off.get("x")), int(off.get("y")), int(ext.get("cx")), int(ext.get("cy")), int(cho.get("x")), int(cho.get("y")), int(che.get("cx")), int(che.get("cy"))]
            if marco:
                gx, gy, gw, gh, cx, cy, cw, ch = marco
                sx, sy = (gw / cw if cw else 1), (gh / ch if ch else 1)
                g[0], g[1], g[2], g[3] = gx + (g[0] - cx) * sx, gy + (g[1] - cy) * sy, g[2] * sx, g[3] * sy
            return "".join(self.forma(h, g) for h in f if h.tag in (P + "sp", P + "pic", P + "cxnSp", P + "grpSp"))
        sppr = f.find(P + "spPr")
        xfrm = sppr.find(A + "xfrm") if sppr is not None else None
        fuentes, tipo, en_diseno = self.fuentes(f) if etiqueta == "sp" else ([], None, None)
        if xfrm is None and en_diseno is not None:
            xfrm = en_diseno.find(P + "spPr/" + A + "xfrm")
        caja = self.caja(xfrm, marco)
        if caja is None:
            return ""
        x, y, w, h = caja
        pos = "left:%spx;top:%spx;width:%spx;height:%spx" % (n(x), n(y), n(w), n(h))
        propia = f.find(".//" + P + "cNvPr")
        paso = ' data-paso="%d"' % self.pasos[propia.get("id")] if propia.get("id") in self.pasos else ""
        giro = int(xfrm.get("rot", 0)) / 60000
        vh, vv = xfrm.get("flipH") == "1", xfrm.get("flipV") == "1"

        if etiqueta == "cxnSp":                # una línea: de una esquina de su caja a la opuesta
            x0, y0, x1, y1 = (w if vh else 0), (h if vv else 0), (0 if vh else w), (0 if vv else h)
            if giro:
                a, cx, cy = math.radians(giro), w / 2, h / 2
                giradas = []
                for px, py in ((x0, y0), (x1, y1)):
                    dx, dy = px - cx, py - cy
                    giradas.append((cx + dx * math.cos(a) - dy * math.sin(a), cy + dx * math.sin(a) + dy * math.cos(a)))
                (x0, y0), (x1, y1) = giradas
            ln = sppr.find(A + "ln")
            color = self.tema.color(ln) or "#000"
            grosor = max(int(ln.get("w", 9525)) * PX, 1) if ln is not None else 1
            m = 12                             # margen del dibujo, para que entren el grosor y la punta de flecha
            punta = ""
            cola = ln.find(A + "tailEnd") if ln is not None else None
            if cola is not None and cola.get("type") not in (None, "none"):
                largo = math.hypot(x1 - x0, y1 - y0) or 1
                ux, uy = (x1 - x0) / largo, (y1 - y0) / largo
                t = max(grosor * 3.2, 7)
                bx, by = x1 - ux * t, y1 - uy * t
                punta = '<polygon points="%s,%s %s,%s %s,%s" fill="%s"/>' % (
                    n(x1 + m), n(y1 + m), n(bx - uy * t * 0.45 + m), n(by + ux * t * 0.45 + m), n(bx + uy * t * 0.45 + m), n(by - ux * t * 0.45 + m), color)
                x1, y1 = bx + ux, by + uy
            return ('<svg class="f" data-rol="linea"%s style="left:%spx;top:%spx" width="%s" height="%s"><line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s"/>%s</svg>'
                    % (paso, n(x - m), n(y - m), n(w + 2 * m), n(h + 2 * m), n(x0 + m), n(y0 + m), n(x1 + m), n(y1 + m), color, n(grosor), punta))

        estilo = [pos] + self.estilo_de_forma(sppr)
        if giro:
            estilo.append("transform:rotate(%sdeg)" % n(giro))

        if etiqueta == "pic":
            blip = f.find(".//" + A + "blip")
            ruta = self.paq.rels(self.parte)[blip.get(R + "embed")][1]
            nombre = posixpath.basename(ruta)
            datos = vista_actual(self.paq.zip.read(ruta))
            dibujo = os.path.join(CORRECCIONES, "ecuaciones", (propia.get("name") or "").replace("Ecuación ", "") + ".svg")
            if (propia.get("name") or "").startswith("Ecuación ") and os.path.exists(dibujo):      # una ecuación: va el SVG, no el PNG
                nombre = "ecuacion_" + os.path.basename(dibujo)
                with open(dibujo, "rb") as g:
                    datos = g.read()
            self.usados[nombre] = datos
            alt = f.find(".//" + P + "cNvPr").get("descr") or ""
            rec = f.find(".//" + A + "srcRect")
            l, t, r, b = ((int(rec.get(k, 0)) / 100000 for k in "ltrb") if rec is not None else (0, 0, 0, 0))
            interior = ""
            if abs(l) + abs(t) + abs(r) + abs(b) > 1e-4:      # recortada: la imagen entera es más grande que su caja
                iw, ih = w / (1 - l - r), h / (1 - t - b)
                interior = "position:absolute;left:%spx;top:%spx;width:%spx;height:%spx" % (n(-l * iw), n(-t * ih), n(iw), n(ih))
            alfa = blip.find(A + "alphaModFix")
            if alfa is not None and alfa.get("amt"):
                estilo.append("opacity:%s" % n(int(alfa.get("amt")) / 100000))
            src = "multimedia/imagenes/" + urllib.parse.quote(nombre)
            video = video_de(datos, self.tapas) if not interior else None
            if video:
                self.videos.append(video)
                return ('<div class="f" data-rol="video"%s style="%s"><video src="multimedia/videos/%s" poster="%s" muted loop playsinline preload="metadata"%s></video></div>'
                        % (paso, ";".join(estilo), urllib.parse.quote(video + ".mp4"), src, ' aria-label="%s"' % html.escape(alt) if alt else ""))
            return '<div class="f" data-rol="%s"%s style="%s"><img src="%s" alt="%s" draggable="false"%s></div>' % (
                "ecuacion" if nombre.startswith("ecuacion_") else "imagen", paso, ";".join(estilo), src, html.escape(alt), ' style="%s"' % interior if interior else "")

        cuerpo = f.find(P + "txBody")
        con_texto = cuerpo is not None and any((t.text or "").strip() for t in cuerpo.iter(A + "t"))
        relleno = any(s.startswith("background") for s in estilo)
        if tipo == "title":
            rol = "titulo"
            self.titulo = " ".join("".join(t.text or "" for t in cuerpo.iter(A + "t")).split())
        elif tipo == "sldNum":
            rol = "numero"
        elif tipo is not None and self.nombre_diseno == "Contenido":
            rol = "rotulo"
        elif not con_texto:
            rol = "punto" if "border-radius:50%" in estilo else "tarjeta"
            if not relleno and not any(s.startswith("border") for s in estilo):
                return ""                      # una caja de texto vacía y sin fondo: no se ve
        else:
            rol = "etiqueta" if relleno else "texto"
        interior = ""
        if con_texto:
            bp = cuerpo.find(A + "bodyPr")
            bp_diseno = en_diseno.find(P + "txBody/" + A + "bodyPr") if en_diseno is not None and en_diseno.find(P + "txBody") is not None else None
            def de_caja(nombre, defecto):
                for b in (bp, bp_diseno):
                    if b is not None and b.get(nombre) is not None:
                        return b.get(nombre)
                return defecto
            relleno_caja = " ".join(n(int(de_caja(k, d)) * PX) + "px" for k, d in (("tIns", 45720), ("rIns", 91440), ("bIns", 45720), ("lIns", 91440)))
            ancla = {"ctr": "center", "b": "flex-end"}.get(de_caja("anchor", "t"), "flex-start")
            interior = '<div class="tx" style="padding:%s;justify-content:%s">%s</div>' % (
                relleno_caja, ancla, Texto(self.tema, fuentes, self.numero).parrafos(cuerpo, self.pasos_parrafo.get(propia.get("id"))))
        return '<div class="f" data-rol="%s"%s style="%s">%s</div>' % (rol, paso, ";".join(estilo), interior)

    def fondo(self):
        for raiz, parte in ((self.raiz, self.parte), (self.diseno, self.diseno_parte), (self.maestro, self.maestro_parte)):
            bg = raiz.find(P + "cSld/" + P + "bg/" + P + "bgPr")
            if bg is None:
                continue
            blip = bg.find(".//" + A + "blip")
            if blip is not None:
                ruta = self.paq.rels(parte)[blip.get(R + "embed")][1]
                self.usados[posixpath.basename(ruta)] = vista_actual(self.paq.zip.read(ruta))
                return "background-image:url('multimedia/imagenes/%s')" % urllib.parse.quote(posixpath.basename(ruta))
            if self.tema.color(bg):
                return "background-color:" + self.tema.color(bg)
        return "background-color:#fff"

    def notas(self):
        parte = self.paq.relacionada(self.parte, "notesSlide")
        if not parte:
            return ""
        for sp in self.paq.xml(parte).iter(P + "sp"):
            ph = sp.find(".//" + P + "nvPr/" + P + "ph")
            if ph is not None and ph.get("type") == "body" and sp.find(P + "txBody") is not None:
                return "\n".join("".join(t.text or "" for t in p.iter(A + "t")) for p in sp.find(P + "txBody").findall(A + "p")).strip()
        return ""

    def html(self):
        arbol = self.raiz.find(P + "cSld/" + P + "spTree")
        formas = "".join(self.forma(f) for f in arbol if f.tag in (P + "sp", P + "pic", P + "cxnSp", P + "grpSp"))
        seccion = ('<section class="d" data-n="%d" data-diseno="%s" data-titulo="%s" data-pasos="%d">%s<aside class="notas">%s</aside></section>'
                   % (self.numero, html.escape(self.nombre_diseno), html.escape(self.titulo), self.cuantos_pasos, formas, html.escape(self.notas())))
        return '<div class="fondo" data-n="%d" style="%s"></div>' % (self.numero, self.fondo()), seccion


# ------------------------------------------------------------------------------------------------ pasos medidos
def pasos_medidos(cuantas=6, por_particula=700):
    """Los pasos entre cuadros seguidos de las microesferas libres con trayectoria más larga, sin la deriva (se le resta
    a cada una su paso medio). Con estos pasos se mueve la partícula de la animación. Devuelve (pasos [µm], dt [s])."""
    ruta = os.path.join(PINZAS, "datos", GRABACION_PASOS, "trayectorias.csv")
    por_id = {}
    with open(ruta, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["x_um"] and r["interpolado"] in ("0", "0.0", "") and r["colision"] in ("0", "0.0", ""):
                por_id.setdefault(r["particula"], []).append((int(float(r["cuadro"])), float(r["t_s"]), float(r["x_um"]), float(r["y_um"])))
    pasos, dts = [], []
    for pid in sorted(por_id, key=lambda k: -len(por_id[k]))[:cuantas]:
        tr = por_id[pid]
        propios = [(b[2] - a[2], b[3] - a[3]) for a, b in zip(tr, tr[1:]) if b[0] - a[0] == 1]
        dts += [b[1] - a[1] for a, b in zip(tr, tr[1:]) if b[0] - a[0] == 1]
        mx, my = sum(p[0] for p in propios) / len(propios), sum(p[1] for p in propios) / len(propios)
        pasos += [(round(dx - mx, 4), round(dy - my, 4)) for dx, dy in propios[:por_particula]]
    dts.sort()
    return pasos, dts[len(dts) // 2]


def caminos_del_cierre(cada=4, largo_min=60):
    """Las trayectorias de las microesferas libres de la grabación del cierre, en píxeles del escenario y con el mismo
    encuadre que la imagen de armado/tapas.py (el sensor girado 180°, una imagen de 1920 px recortada desde la fila 230).
    Un punto cada `cada` cuadros. Devuelve (caminos, quedan, láser [x, y], duración [s]); cada camino es
    [t, x, y, t, x, y, ...] y `quedan` dice, de cada uno, si su partícula sigue a la vista cuando el camino termina.

    Para que no quede ningún camino sin su partícula:
    - si el seguimiento se cortó y la misma partícula sigue con otro número (empieza a menos de 1 s y de 25 px de
      donde terminó la otra), los dos tramos se unen;
    - se sacan los pedacitos: menos de 15 s, menos de 200 px de recorrido, o enteros fuera del cuadro;
    - la partícula queda dibujada donde termina su camino, salvo que termine saliendo del cuadro."""
    carpeta = os.path.join(PINZAS, "datos", GRABACION_CIERRE)
    a_escenario = lambda x, y: (round(1280 - x, 1), round(1024 - y - 230 / 1.5, 1))
    atrapadas = set()
    with open(os.path.join(carpeta, "atrapada.csv"), encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["particula"]:
                atrapadas.add(int(float(r["particula"])))
    por_id, duracion = {}, 0.0
    with open(os.path.join(carpeta, "trayectorias.csv"), encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            pid = int(float(r["particula"]))
            if r["x_px"] and pid not in atrapadas and r["colision"] in ("0", "0.0", ""):
                por_id.setdefault(pid, []).append((float(r["t_s"]), float(r["x_px"]), float(r["y_px"])))
                duracion = max(duracion, float(r["t_s"]))
    tramos = sorted((tr for tr in por_id.values() if len(tr) >= largo_min), key=lambda tr: tr[0][0])
    unidos = []
    for tr in tramos:                          # une cada tramo con el que termina justo donde este empieza
        previo = next((u for u in unidos if 0 <= tr[0][0] - u[-1][0] < 1.0 and math.hypot(tr[0][1] - u[-1][1], tr[0][2] - u[-1][2]) < 25), None)
        if previo is not None:
            previo.extend(tr)
        else:
            unidos.append(list(tr))
    caminos, quedan = [], []
    for tr in unidos:
        puntos = tr[::cada] + ([tr[-1]] if (len(tr) - 1) % cada else [])
        camino = []
        for t, x, y in puntos:
            camino += [round(t, 2), *a_escenario(x, y)]
        xs, ys = camino[1::3], camino[2::3]
        recorrido = sum(abs(xs[i] - xs[i - 1]) + abs(ys[i] - ys[i - 1]) for i in range(1, len(xs)))
        a_la_vista = any(0 < x < 1280 and 0 < y < 720 for x, y in zip(xs, ys))
        if camino[-3] - camino[0] < 15 or recorrido < 200 or not a_la_vista:
            continue
        caminos.append(camino)
        quedan.append(30 < xs[-1] < 1250 and 30 < ys[-1] < 690)
    with open(os.path.join(PINZAS, "datos", "catalogo.csv"), encoding="utf-8", newline="") as f:
        fila = next(r for r in csv.DictReader(f) if r["grabacion"] == GRABACION_CIERRE)
    return caminos, quedan, list(a_escenario(float(fila["laser_x_px"]), float(fila["laser_y_px"]))), duracion


# ------------------------------------------------------------------------------------------------ armado
PAGINA = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>Pinzas ópticas</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet" href="codigo/presentacion.css">
</head>
<body>
<div id="escenario">
<div id="fondos">
%(fondos)s
</div>
<canvas id="caminos"></canvas>
<div id="diapositivas">
%(diapositivas)s
</div>
<canvas id="guia"></canvas>
</div>
<div id="notas" hidden></div>
<script src="codigo/pasos_medidos.js"></script>
<script src="codigo/caminos.js"></script>
<script src="codigo/guion.js"></script>
<script src="codigo/mundo.js"></script>
<script src="codigo/presentacion.js"></script>
</body>
</html>
"""


COMO_USAR = """PINZAS ÓPTICAS — presentación

Abrir «PINZAS ÓPTICAS.html» con doble clic (Chrome, Edge o Firefox). No necesita internet ni instalar nada,
pero hay que llevar la carpeta entera: el html usa lo que está en «multimedia» y en «codigo».

Teclas
  F                          pantalla completa (Esc para salir)
  flecha derecha, espacio,   siguiente: el próximo bloque de la diapositiva y,
  Enter, AvPág, clic         cuando ya está completa, la diapositiva que sigue
  flecha izquierda, RePág,   anterior: esconde el último bloque o vuelve a la
  Retroceso, clic derecho    diapositiva de antes (completa)
  Inicio / Fin               primera / última
  un número y Enter          ir a esa diapositiva
  N                          notas del orador (abajo)
  clic sobre un video        lo pausa o lo sigue

Los videos arrancan solos al llegar a su diapositiva y se repiten.
Si se agrega «?estatico» al final de la dirección, se ve sin animaciones.

Se armó desde «%(pptx)s» con pinzas ópticas/presentación/html/armar_html.py.
"""


def dibujar_mates(secciones):
    """Llena los huecos de las fórmulas en línea con su dibujo (un SVG de MathJax, que toma el color y el cuerpo del
    texto que lo rodea y se apoya en su línea de base)."""
    if not MATES:
        return secciones
    entrada, salida = os.path.join(CORRECCIONES, "_en_linea.json"), os.path.join(CORRECCIONES, "_en_linea_medidas.json")
    with open(entrada, "w", encoding="utf-8") as f:
        json.dump([{"id": str(k), "tex": tex, "bloque": False} for tex, k in MATES.items()], f)
    try:
        subprocess.run(["bun", os.path.join(CORRECCIONES, "mates.js"), entrada, salida], check=True, stdout=subprocess.DEVNULL)
        with open(salida, encoding="utf-8") as f:
            medidas = json.load(f)
    finally:
        for ruta in (entrada, salida):
            if os.path.exists(ruta):
                os.remove(ruta)
    def dibujo(k):
        m = medidas[k]
        return m["svg"].replace("<svg ", '<svg style="width:%sem;height:%sem;vertical-align:%sem" ' % (("%.3f" % m["ancho"]), ("%.3f" % m["alto"]), ("%.3f" % -m["bajo"])), 1)
    return [re.sub("\x01M(\\d+)\x01", lambda m: dibujo(m.group(1)), s) for s in secciones]


def armar(pptx, salida):
    paq = Paquete(pptx)
    presentacion = paq.xml("ppt/presentation.xml")
    partes = [paq.rels("ppt/presentation.xml")[s.get(R + "id")][1] for s in presentacion.find(P + "sldIdLst")]
    maestro = paq.relacionada(paq.relacionada(partes[0], "slideLayout"), "slideMaster")
    tema, tapas, usados = Tema(paq, maestro), tapas_de_videos(), {}
    fondos, secciones, videos = [], [], []
    for i, parte in enumerate(partes, 1):
        d = Diapositiva(paq, tema, parte, i, presentacion, tapas, usados)
        fondo, seccion = d.html()
        fondos.append(fondo), secciones.append(seccion)
        videos += d.videos
        if d.videos:
            print("  diapositiva %2d: %s" % (i, ", ".join(d.videos)))

    secciones = dibujar_mates(secciones)
    if SIN_LATEX:
        print("  fórmulas en línea sin LaTeX (quedan en cursiva; agregarlas a mates_en_linea.json): " + " · ".join(sorted(SIN_LATEX)))
    for carpeta in ("multimedia/imagenes", "multimedia/videos", "multimedia/fuentes", "codigo"):
        os.makedirs(os.path.join(salida, carpeta), exist_ok=True)
    for nombre, datos in usados.items():
        with open(os.path.join(salida, "multimedia", "imagenes", nombre), "wb") as f:
            f.write(datos)
    for v in sorted(set(videos)):
        destino = os.path.join(salida, "multimedia", "videos", v + ".mp4")
        origen = os.path.join(CLIPS, v + ".mp4")
        if not os.path.exists(destino) or os.path.getsize(destino) != os.path.getsize(origen) or os.path.getmtime(destino) < os.path.getmtime(origen):
            shutil.copy2(origen, destino)
    for origen in glob.glob(os.path.join(CLIPS, "recorrido_*.mp4")):          # los recorridos de la cámara
        shutil.copy2(origen, os.path.join(salida, "multimedia", "videos", os.path.basename(origen)))
    for f in ("presentacion.css", "presentacion.js", "mundo.js", "guion.js"):
        shutil.copy2(os.path.join(AQUI, f), os.path.join(salida, "codigo", f))
    for f in os.listdir(os.path.join(AQUI, "fuentes")):
        shutil.copy2(os.path.join(AQUI, "fuentes", f), os.path.join(salida, "multimedia", "fuentes", f))
    caminos, quedan, laser, duracion = caminos_del_cierre()
    with open(os.path.join(salida, "codigo", "caminos.js"), "w", encoding="utf-8", newline="\n") as f:
        f.write("// Trayectorias medidas de las microesferas libres de %s (t [s], x, y [px del escenario]), para el cierre.\n" % GRABACION_CIERRE)
        f.write("window.CAMINOS = {dur: %.2f, laser: %s, quedan: %s, caminos: %s};\n"
                % (duracion, json.dumps(laser), json.dumps(quedan), json.dumps(caminos, separators=(",", ":"))))
    pasos, dt = pasos_medidos()
    with open(os.path.join(salida, "codigo", "pasos_medidos.js"), "w", encoding="utf-8", newline="\n") as f:
        f.write("// Pasos medidos entre cuadros seguidos (µm), sin la deriva: microesferas libres de %s, un cuadro cada %.4f s.\n" % (GRABACION_PASOS, dt))
        f.write("window.PASOS_MEDIDOS = {dt: %.4f, pasos: %s};\n" % (dt, json.dumps(pasos, separators=(",", ":"))))
    with open(os.path.join(salida, "PINZAS ÓPTICAS.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(PAGINA % {"fondos": "\n".join(fondos), "diapositivas": "\n".join(secciones)})
    with open(os.path.join(salida, "CÓMO USAR.txt"), "w", encoding="utf-8-sig", newline="\r\n") as f:
        f.write(COMO_USAR % {"pptx": os.path.basename(pptx)})
    sin_video = sorted(set(tapas) - set(videos))
    print("%d diapositivas, %d imagenes, %d videos, %d fórmulas en línea (%d pasos medidos, %d caminos) -> %s" % (len(partes), len(usados), len(set(videos)), len(MATES), len(pasos), len(caminos), salida))
    if sin_video:
        print("  videos que no aparecen en ninguna diapositiva: " + ", ".join(sin_video))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    armar(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else SALIDA)
