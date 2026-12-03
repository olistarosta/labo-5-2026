"""Herramientas para corregir un pptx bajado de Drive sin rehacerlo: mover y limpiar formas, reescribir párrafos con
matemática en línea, poner ecuaciones hechas en LaTeX (mates.js), cambiar imágenes y agregar apariciones por clic.

Lo usa corregir.py. Necesita python-pptx (no está en el entorno global: se pasa la carpeta con PYLIB, ver LEEME.md).
"""
import copy
import hashlib
import json
import os
import re
import subprocess
import sys

if os.environ.get("PYLIB"):
    sys.path.insert(0, os.environ["PYLIB"])
from lxml import etree                     # noqa: E402
from PIL import ImageFont                  # noqa: E402
from pptx import Presentation              # noqa: E402
from pptx.util import Emu                  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
NS = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main",
      "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
EMU = 914400


def q(nombre):
    pre, local = nombre.split(":")
    return "{%s}%s" % (NS[pre], local)


def emu(pulgadas):
    return Emu(int(round(pulgadas * EMU)))


# ------------------------------------------------------------------------------------------------- medidas del texto
# Dónde pone PowerPoint la línea de base de un texto en Arial (medido con calibrar.py): desde el borde de arriba del
# cuadro, la primera línea queda a (0.972 + 0.42·(interlineado − 1)) cuerpos; cada línea siguiente, 1.149·interlineado.
def base_texto(y, pt, lin=1.15, linea=0, margen=0.0):
    em = pt / 72
    return y + margen + (0.972 + 0.42 * (lin - 1)) * em + linea * 1.149 * lin * em


def base_centrada(centro, pt, lin=1.15):
    """Línea de base de un renglón solo en un cuadro con el texto centrado en vertical."""
    return centro + (0.372 + 0.18 * (lin - 1)) * pt / 72


_LETRAS = {}


def ancho_texto(texto, pt, negrita=False, letra=None):
    """Ancho en pulgadas de un texto en Arial (o en la letra que se pase, un .ttf)."""
    ruta = letra or ("C:/Windows/Fonts/arialbd.ttf" if negrita else "C:/Windows/Fonts/arial.ttf")
    if ruta not in _LETRAS:
        _LETRAS[ruta] = ImageFont.truetype(ruta, 1000)
    return _LETRAS[ruta].getlength(texto) / 1000 * pt / 72


# ------------------------------------------------------------------------------------------------- matemática en línea
GRIEGAS = {"alpha": "α", "eta": "η", "delta": "δ", "kappa": "κ", "theta": "θ", "sigma": "σ", "tau": "τ", "gamma": "γ",
           "Delta": "Δ", "xi": "ξ", "pi": "π", "mu": "µ"}
SIGNOS = {"approx": " ≈ ", "propto": " ∝ ", "mid": " | ", "partial": "∂", "ln": " ln ", "pm": " ± ", "cdot": "·", "hat": ""}
LETRA_MATE = "Cambria"      # la matemática en línea, en el pptx (Cambria tiene cursiva de verdad; Cambria Math, no)
EN_LINEA = {}        # clave del texto plano → LaTeX (lo lee armar_html.py para dibujarlo con MathJax)


def _grupo(tex, i):
    """El grupo que empieza en tex[i]: entre llaves, o un solo carácter. Devuelve (contenido, siguiente índice)."""
    if tex[i] == "{":
        n, j = 1, i + 1
        while n:
            n += {"{": 1, "}": -1}.get(tex[j], 0)
            j += 1
        return tex[i + 1:j - 1], j
    if tex[i] == "\\":
        m = re.match(r"\\[A-Za-z]+", tex[i:])
        return m.group(0), i + m.end()
    return tex[i], i + 1


def plano(tex):
    """LaTeX sencillo → tramos de texto plano [(texto, desplazamiento)], con 0, -25000 (subíndice) o 30000 (superíndice)."""
    sal, i = [], 0

    def poner(t, base=0):
        if t:
            if sal and sal[-1][1] == base:
                sal[-1] = (sal[-1][0] + t, base)
            else:
                sal.append((t, base))

    while i < len(tex):
        c = tex[i]
        if c in "_^":
            g, i = _grupo(tex, i + 1)
            poner("".join(t for t, _ in plano(g)), -25000 if c == "_" else 30000)
        elif c == "\\":
            if tex[i + 1] in ",;!: ":
                poner(" " if tex[i + 1] in "; " else "")
                i += 2
                continue
            m = re.match(r"\\([A-Za-z]+)", tex[i:])
            nombre, i = m.group(1), i + m.end()
            if nombre in ("mathrm", "text", "mathcal", "operatorname"):
                g, i = _grupo(tex, i)
                poner("ℒ" if (nombre == "mathcal" and g == "L") else g)
            elif nombre == "tfrac":
                a, i = _grupo(tex, i)
                b, i = _grupo(tex, i)
                poner("½ " if (a, b) == ("1", "2") else a + "/" + b)
            elif nombre in GRIEGAS:
                poner(GRIEGAS[nombre])
            elif nombre in SIGNOS:
                poner(SIGNOS[nombre])
            else:
                raise ValueError("no sé pasar a texto plano «\\%s» (en %s)" % (nombre, tex))
        elif c == "=":
            poner(" = ")
            i += 1
        elif c == "-":
            poner("−")
            i += 1
        elif c in " {}":
            i += 1
        else:
            poner(c)
            i += 1
    return [(re.sub(r" {2,}", " ", t), b) for t, b in sal]


def clave(tramos):
    return "".join(t if not b else ("_{%s}" if b < 0 else "^{%s}") % t for t, b in tramos).strip()


def _rpr_mate(rpr0, base):
    r = copy.deepcopy(rpr0)
    for et in ("a:latin", "a:ea", "a:cs", "a:sym"):
        for e in r.findall(q(et)):
            r.remove(e)
    r.attrib.pop("b", None)
    r.set("i", "1")
    if base:
        r.set("baseline", str(base))
    for et in ("a:latin", "a:ea", "a:cs", "a:sym"):
        etree.SubElement(r, q(et)).set("typeface", LETRA_MATE)
    return r


def _tramo(rpr, texto):
    r = etree.Element(q("a:r"))
    r.append(rpr)
    etree.SubElement(r, q("a:t")).text = texto
    return r


def escribir(p, marcado, plantilla=None):
    """Reescribe el párrafo `p` con `marcado`: texto común, $LaTeX$ (matemática en línea: en el pptx queda en Cambria
    cursiva; en la página se dibuja con MathJax), **negrita** y saltos de línea (\\n). Conserva el formato del párrafo y
    toma el del texto de `plantilla` (un tramo) o del primer tramo que no sea matemática."""
    tramos = p.findall(q("a:r"))
    if plantilla is None:
        comunes = [r for r in tramos if r.find(q("a:rPr")) is not None and (r.findtext(q("a:t")) or "").strip()
                   and not any(e.get("typeface") in ("Cambria Math", LETRA_MATE) for e in r.find(q("a:rPr")).findall(q("a:latin")))]
        plantilla = (comunes or tramos)[0]
    rpr0 = copy.deepcopy(plantilla.find(q("a:rPr")))
    rpr0.attrib.pop("baseline", None)
    for e in list(p):
        if e.tag in (q("a:r"), q("a:br"), q("a:fld")):
            p.remove(e)
    fin = p.find(q("a:endParaRPr"))
    nuevos = []
    for trozo in re.split(r"(\$[^$]+\$|\*\*[^*]+\*\*|\n)", marcado):
        if not trozo:
            continue
        if trozo == "\n":
            br = etree.Element(q("a:br"))
            br.append(copy.deepcopy(rpr0))
            nuevos.append(br)
        elif trozo.startswith("$"):
            tex = trozo[1:-1]
            partes = plano(tex)
            EN_LINEA[clave(partes)] = tex
            nuevos += [_tramo(_rpr_mate(rpr0, base), t) for t, base in partes]
        elif trozo.startswith("**"):
            r = copy.deepcopy(rpr0)
            r.set("b", "1")
            nuevos.append(_tramo(r, trozo[2:-2]))
        else:
            r = copy.deepcopy(rpr0)
            if plantilla.find(q("a:rPr")).get("b") != "1":
                r.attrib.pop("b", None)
            nuevos.append(_tramo(r, trozo))
    for n in nuevos:
        if fin is not None:
            fin.addprevious(n)
        else:
            p.append(n)


# ------------------------------------------------------------------------------------------------- texto de las formas
def parrafos(forma):
    return forma._element.find(q("p:txBody")).findall(q("a:p"))


def texto_de(p):
    return "".join(r.findtext(q("a:t")) or "" for r in p.findall(q("a:r")))


def fundir(p):
    """Une los tramos seguidos que tienen el mismo formato (Drive corta las palabras en tramos sueltos)."""
    anterior = None
    for e in list(p):
        if e.tag != q("a:r"):
            anterior = None
            continue
        if anterior is not None and etree.tostring(anterior.find(q("a:rPr"))) == etree.tostring(e.find(q("a:rPr"))):
            anterior.find(q("a:t")).text = (anterior.findtext(q("a:t")) or "") + (e.findtext(q("a:t")) or "")
            p.remove(e)
        else:
            anterior = e if e.find(q("a:rPr")) is not None else None


def cambiar(forma, viejo, nuevo, veces=1):
    """Cambia un texto por otro dentro de un tramo de la forma. Falla si no aparece la cantidad de veces esperada."""
    hechas = 0
    for p in parrafos(forma):
        for r in p.findall(q("a:r")):
            t = r.find(q("a:t"))
            if t is not None and t.text and viejo in t.text:
                hechas += t.text.count(viejo)
                t.text = t.text.replace(viejo, nuevo)
    if hechas != veces:
        raise ValueError("«%s» aparece %d veces en «%s» (se esperaban %d)" % (viejo, hechas, forma.name, veces))


def quitar_parrafos_vacios(forma, antes_pt=None):
    """Saca los párrafos vacíos que hacen de separación y, si se pide, pone ese espacio antes de cada párrafo."""
    ps = parrafos(forma)
    for p in ps:
        if not texto_de(p).strip() and len(parrafos(forma)) > 1:
            p.getparent().remove(p)
    if antes_pt is not None:
        for k, p in enumerate(parrafos(forma)):
            espacio_antes(p, antes_pt if k else 0)


def espacio_antes(p, pt):
    ppr = p.find(q("a:pPr"))
    if ppr is None:
        ppr = etree.Element(q("a:pPr"))
        p.insert(0, ppr)
    viejo = ppr.find(q("a:spcBef"))
    nuevo = etree.Element(q("a:spcBef"))
    etree.SubElement(nuevo, q("a:spcPts")).set("val", str(int(pt * 100)))
    if viejo is not None:
        ppr.replace(viejo, nuevo)
    else:
        lugar = ppr.find(q("a:lnSpc"))
        (lugar.addnext if lugar is not None else lambda e: ppr.insert(0, e))(nuevo)


def interlineado(forma, pct):
    """El mismo interlineado (en %) en todos los párrafos de la forma."""
    for p in parrafos(forma):
        ppr = p.find(q("a:pPr"))
        for viejo in ppr.findall(q("a:lnSpc")):
            ppr.remove(viejo)
        nuevo = etree.Element(q("a:lnSpc"))
        etree.SubElement(nuevo, q("a:spcPct")).set("val", str(int(pct * 1000)))
        ppr.insert(0, nuevo)


def alinear(p, donde):
    p.find(q("a:pPr")).set("algn", donde)


def cuerpo(forma):
    return forma._element.find(q("p:txBody")).find(q("a:bodyPr"))


def sin_margenes(forma):
    """Deja el cuadro de texto sin márgenes internos, sin mover el texto en vertical: así el texto arranca en el borde
    izquierdo del cuadro, que es el de la grilla, y se alinea con el título y con las tarjetas."""
    b = cuerpo(forma)
    arriba, abajo = int(b.get("tIns", 45720)), int(b.get("bIns", 45720))
    if not (int(b.get("lIns", 91440)) or arriba):
        return
    for lado in ("lIns", "rIns", "tIns", "bIns"):
        b.set(lado, "0")
    forma.top = Emu(forma.top + arriba)
    forma.height = Emu(max(forma.height - arriba - abajo, 0))


def anclar(forma, donde):
    cuerpo(forma).set("anchor", donde)


def mover(forma, x=None, y=None, w=None, h=None):
    if x is not None:
        forma.left = emu(x)
    if y is not None:
        forma.top = emu(y)
    if w is not None:
        forma.width = emu(w)
    if h is not None:
        forma.height = emu(h)
    return forma


def borrar(*formas):
    for f in formas:
        f._element.getparent().remove(f._element)


def caja(pres):
    """(x, y, w, h) en pulgadas de una forma."""
    return lambda f: (f.left / EMU, f.top / EMU, f.width / EMU, f.height / EMU)


# ------------------------------------------------------------------------------------------------- formas nuevas
_CAJA = """<p:sp xmlns:p="%(p)s" xmlns:a="%(a)s"><p:nvSpPr><p:cNvPr id="{id}" name="{nombre}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>
<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/><a:ln><a:noFill/></a:ln></p:spPr>
<p:txBody><a:bodyPr anchorCtr="0" anchor="{ancla}" bIns="0" lIns="0" spcFirstLastPara="1" rIns="0" wrap="square" tIns="0"><a:noAutofit/></a:bodyPr><a:lstStyle/>
<a:p><a:pPr indent="0" lvl="0" marL="0" marR="0" rtl="0" algn="{alin}"><a:lnSpc><a:spcPct val="{lin}"/></a:lnSpc><a:spcBef><a:spcPts val="0"/></a:spcBef><a:spcAft><a:spcPts val="0"/></a:spcAft><a:buNone/></a:pPr>
<a:r><a:rPr lang="es-AR" sz="{sz}"{negrita}><a:solidFill><a:schemeClr val="{color}"/></a:solidFill></a:rPr><a:t>x</a:t></a:r>
<a:endParaRPr sz="{sz}"><a:solidFill><a:schemeClr val="{color}"/></a:solidFill></a:endParaRPr></a:p></p:txBody></p:sp>""" % NS


def id_libre(diapositiva):
    return max(int(e.get("id")) for e in diapositiva._element.iter(q("p:cNvPr"))) + 1


def cuadro_de_texto(diapositiva, nombre, x, y, w, h, marcado, pt=16, negrita=False, ancla="t", alin="l", lin=115, color="dk1"):
    xml = _CAJA.format(id=id_libre(diapositiva), nombre=nombre, x=emu(x), y=emu(y), w=emu(w), h=emu(h), ancla=ancla, alin=alin,
                       lin=lin * 1000, sz=int(pt * 100), negrita=' b="1"' if negrita else "", color=color)
    diapositiva.shapes._spTree.append(etree.fromstring(xml))
    forma = diapositiva.shapes[-1]
    escribir(parrafos(forma)[0], marcado)
    return forma


def cambiar_imagen(forma, ruta):
    """La misma forma, con otra imagen adentro."""
    _, rid = forma.part.get_or_add_image_part(ruta)
    forma._element.find(".//" + q("a:blip")).set(q("r:embed"), rid)
    for lado in ("l", "r", "t", "b"):
        rec = forma._element.find(".//" + q("a:srcRect"))
        if rec is not None:
            rec.attrib.pop(lado, None)
    return forma


def huella(ruta):
    return hashlib.sha1(open(ruta, "rb").read()).hexdigest()


# ------------------------------------------------------------------------------------------------- ecuaciones
class Ecuaciones:
    """Las ecuaciones sueltas: se dibujan todas juntas con mates.js y después se ponen como imágenes."""

    def __init__(self, fuentes, carpeta, px_por_em=160):
        self.fuentes, self.carpeta = fuentes, carpeta
        os.makedirs(carpeta, exist_ok=True)
        entrada, salida = os.path.join(carpeta, "_entrada.json"), os.path.join(carpeta, "_medidas.json")
        json.dump([{"id": k, "tex": v, "bloque": not k.endswith("_linea")} for k, v in fuentes.items()], open(entrada, "w", encoding="utf-8"))
        subprocess.run(["bun", os.path.join(AQUI, "mates.js"), entrada, salida, carpeta, str(px_por_em)], check=True)
        self.medidas = json.load(open(salida, encoding="utf-8"))
        os.remove(entrada)
        os.remove(salida)

    def tam(self, nombre, pt):
        m = self.medidas[nombre]
        return m["ancho"] * pt / 72, m["alto"] * pt / 72

    def poner(self, diapositiva, nombre, x, base=None, centro=None, pt=20, hasta=None):
        """Pone la ecuación con su borde izquierdo en x y su línea de base en `base` (o centrada en `centro`). Con
        `hasta`, si no entra antes de esa x se achica lo justo."""
        m = self.medidas[nombre]
        if hasta is not None and x + m["ancho"] * pt / 72 > hasta:
            pt = (hasta - x) / m["ancho"] * 72
        em = pt / 72
        w, h = m["ancho"] * em, m["alto"] * em
        arriba = base - (m["alto"] - m["bajo"]) * em if base is not None else centro - h / 2
        img = diapositiva.shapes.add_picture(os.path.join(self.carpeta, nombre + ".png"), emu(x), emu(arriba), emu(w), emu(h))
        img.name = "Ecuación " + nombre
        img._element.find(".//" + q("p:cNvPr")).set("descr", self.fuentes[nombre])
        return img


# ------------------------------------------------------------------------------------------------- apariciones por clic
def _objetivo(t):
    if isinstance(t, tuple):
        return '<p:spTgt spid="%d"><p:txEl><p:pRg st="%d" end="%d"/></p:txEl></p:spTgt>' % (t[0].shape_id, t[1], t[1])
    return '<p:spTgt spid="%d"/>' % t.shape_id


def animar(diapositiva, clics, ms=400):
    """Apariciones por clic: `clics` es una lista de grupos; cada grupo aparece junto, con un clic. Un elemento de un
    grupo es una forma o (forma, número de párrafo). Lo que no está en ningún grupo se ve desde el principio."""
    n = [2]

    def nid():
        n[0] += 1
        return n[0]

    pasos, construir = [], {}
    for grupo in clics:
        efectos = []
        for k, t in enumerate(grupo):
            obj = _objetivo(t)
            forma = t[0] if isinstance(t, tuple) else t
            if forma._element.tag == q("p:sp") and forma._element.find(q("p:txBody")) is not None:
                construir[forma.shape_id] = "p" if isinstance(t, tuple) else construir.get(forma.shape_id, "")
            efectos.append(
                '<p:par><p:cTn id="%d" presetID="10" presetClass="entr" presetSubtype="0" fill="hold" grpId="0" nodeType="%s"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>'
                '<p:set><p:cBhvr><p:cTn id="%d" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn><p:tgtEl>%s</p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set>'
                '<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="%d" dur="%d"/><p:tgtEl>%s</p:tgtEl></p:cBhvr></p:animEffect>'
                '</p:childTnLst></p:cTn></p:par>' % (nid(), "clickEffect" if k == 0 else "withEffect", nid(), obj, nid(), ms, obj))
        pasos.append('<p:par><p:cTn id="%d" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst>'
                     '<p:par><p:cTn id="%d" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>%s</p:childTnLst></p:cTn></p:par>'
                     '</p:childTnLst></p:cTn></p:par>' % (nid(), nid(), "".join(efectos)))
    lista = "".join('<p:bldP spid="%d" grpId="0"%s/>' % (k, ' build="p"' if v else "") for k, v in construir.items())
    xml = ('<p:timing xmlns:p="%s"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
           '<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>%s</p:childTnLst></p:cTn>'
           '<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
           '<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>'
           '</p:childTnLst></p:cTn></p:par></p:tnLst>%s</p:timing>' % (NS["p"], "".join(pasos), ("<p:bldLst>%s</p:bldLst>" % lista) if lista else ""))
    raiz = diapositiva._element
    for viejo in raiz.findall(q("p:timing")):
        raiz.remove(viejo)
    nuevo = etree.fromstring(xml)
    ext = raiz.find(q("p:extLst"))
    if ext is not None:
        ext.addprevious(nuevo)
    else:
        raiz.append(nuevo)
