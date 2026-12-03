"""Corrige la presentación bajada de Drive («PINZAS ÓPTICAS - FINAL 2.pptx») sin rehacerla ni cambiarle el orden:
alineaciones y márgenes, ecuaciones en LaTeX, figuras a medida, erratas y apariciones por clic.

    python presentación/correcciones/corregir.py [entrada.pptx] [salida.pptx]        (desde «pinzas ópticas/»)

Qué hace, en general:
  - todos los cuadros de texto sin margen interno, para que el texto arranque en la grilla (0.75 y 6.92 in);
  - las ecuaciones sueltas, dibujadas con LaTeX (mates.js) al mismo cuerpo y color; los símbolos dentro de un renglón
    quedan como texto en Cambria cursiva (en la página HTML se dibujan con LaTeX: html/mates_en_linea.json);
  - las figuras de datos propias, rehechas al tamaño con que van (figuras_a_medida.py);
  - erratas y coherencia mecánica del texto; de contenido, solo lo que el grupo decidió el 2/12 (los α y los D de la
    13 con los valores de las tablas, las frases de la 24 debajo de las dos figuras, la fuerza máxima en las conclusiones);
  - apariciones por clic (animaciones de PowerPoint; armar_html.py las lee para la página).
Las formas se buscan por el número que les puso Drive («Google Shape;213;p18» es la 213): vale para ESTA versión.
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import herramientas as H                   # noqa: E402
from herramientas import (alinear, anclar, animar, ancho_texto, base_centrada, base_texto, borrar, cambiar, cambiar_imagen,   # noqa: E402
                          cuadro_de_texto, cuerpo, escribir, espacio_antes, fundir, interlineado, mover, parrafos, q, quitar_parrafos_vacios,
                          sin_margenes, texto_de)

PRES = os.path.join(AQUI, "..")
ENTRADA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PRES, "PINZAS ÓPTICAS - FINAL 2.pptx")
SALIDA = sys.argv[2] if len(sys.argv) > 2 else os.path.join(PRES, "PINZAS ÓPTICAS - FINAL 2 corregida.pptx")
FIGURAS = os.path.join(AQUI, "figuras")

MX, C2, COL, FIN = 0.75, 6.92, 5.67, 12.58          # margen, segunda columna, ancho de columna, borde derecho
MARGEN = 0.15                                        # de la figura dentro de su tarjeta

# ------------------------------------------------------------------------------------------------ ecuaciones sueltas
ECUACIONES = {
    "s11_suma": r"\vec{S}_n = \sum_{i=1}^{n} \vec{r}_i",
    "s11_media": r"\langle \vec{S}_n \rangle = n\,\langle \vec{r}_i \rangle",
    "s11_var": r"\mathrm{Var}(\vec{S}_n) = n\,\mathrm{Var}(\vec{r}_i) = 2n\sigma^2",
    "s11_nulo": r"\langle \vec{r}_i \rangle = 0",
    "s11_D": r"D = \frac{\sigma^2}{2\,\Delta t}",
    "s11_tau": r"\tau = n\,\Delta t",
    "s11_msd": r"\mathrm{MSD}(\tau) \equiv \left\langle \left|\vec{S}(t+\tau) - \vec{S}(t)\right|^2 \right\rangle = \mathrm{Var}(\vec{S}_n) = 4D\tau",
    "s12_media": r"\langle \vec{r}_i \rangle = \vec{v}_d\,\Delta t \neq \vec{0}",
    "s12_msd": r"\mathrm{MSD}(\tau) = \mathrm{Var}(\vec{S}_n) + |\langle \vec{S}_n \rangle|^2 = 4D\tau + |\vec{v}_d|^2\,\tau^2",
    "s12_vd": r"\vec{v}_d",
    "s13_ajuste": r"\mathrm{MSD}(\tau) = 4D\,\tau",
    "s14_stokes": r"D = \frac{k_B T}{6\pi\,\eta\,(R_{\mathrm{ap}} - \delta)}",
    "s15_gauss": r"P(\Delta x;\,\Delta t) = \frac{1}{\sqrt{4\pi D\,\Delta t}}\,\exp\!\left(-\frac{(\Delta x)^2}{4D\,\Delta t}\right)",
    "s19_langevin": r"\gamma\,\dot{x} = -\kappa\,x + \xi(t)",
    "s19_paso": r"p(x_{n+1} \mid x_n) \propto \exp\!\left[-\frac{\kappa\,(x_{n+1} - a\,x_n)^2}{2\,k_B T\,(1 - a^2)}\right]",
    "s19_a": r"a = \exp(-\Delta t/\tau_c), \qquad \tau_c = \gamma/\kappa",
    "s19_boltzmann": r"P(x) \propto \exp\!\left(-\frac{\kappa\,x^2}{2\,k_B T}\right)",
    "s22_hist_linea": r"n_k \approx N\,P(x_k \mid \theta)\,\Delta x",
    "s22_L_linea": r"\mathcal{L}(\theta) = \prod_i P(x_i \mid \theta)",
    "s22_arg_linea": r"\hat{\theta} = \operatorname{arg\,max}\ \ln \mathcal{L}(\theta)",
    # la gaussiana escrita, proporcional y sin normalizar, como en la 19 (ahí se define a); con «a = …» al lado no entraba a 15 pt
    "s23_paso_linea": r"p(x_{n+1} \mid x_n) \propto \exp\!\left[-\kappa\,(x_{n+1} - a\,x_n)^2 / 2 k_B T\,(1 - a^2)\right]",
    "s23_boltzmann_linea": r"P(x) \propto \exp\!\left(-\kappa x^2 / 2 k_B T\right) \;\;\rightarrow\;\; \kappa = k_B T / \mathrm{Var}(x)",
    "s24_U_linea": r"U(x) = -k_B T\,\ln P(x) \approx \kappa\,x^2/2",                 # (con ½ las cifras quedaban de 6 pt)
    "s24_k_linea": r"\kappa = b\,P",
    "s25_F": r"F = \gamma\,\left(v_{\mathrm{part\text{\'ı}cula}} - v_{\mathrm{l\text{\'ı}quido}}\right)",      # la í, con \text: si no, sale en cursiva
}

pres = H.Presentation(ENTRADA)
EC = H.Ecuaciones(ECUACIONES, os.path.join(AQUI, "ecuaciones"))
D = {k + 1: s for k, s in enumerate(pres.slides)}


def F(n, numero):
    """La forma número `numero` (el de Drive) de la diapositiva n."""
    for f in D[n].shapes:
        if f.name.startswith("Google Shape;%d;" % numero):
            return f
    raise KeyError("no está la forma %d en la diapositiva %d" % (numero, n))


def xywh(f):
    return f.left / H.EMU, f.top / H.EMU, f.width / H.EMU, f.height / H.EMU


def tarjeta_con_figura(n, tarjeta, figura, archivo, x, y, ancho_fig, alto_fig, arriba=MARGEN):
    """La tarjeta en (x, y) y adentro la figura nueva, a su tamaño real, con 0.15 in de margen a los costados."""
    mover(F(n, tarjeta), x, y, ancho_fig + 2 * MARGEN, alto_fig + 2 * arriba)
    cambiar_imagen(F(n, figura), os.path.join(FIGURAS, archivo + ".png"))
    mover(F(n, figura), x + MARGEN, y + arriba, ancho_fig, alto_fig)


def flecha(f, x0, x1, y):
    mover(f, x0, y, x1 - x0, 0)


def con_flecha(n, linea, texto, y_centro, x0=MX, largo=0.60, sep=0.20):
    """Una flecha corta y su texto de un renglón, centrados a la misma altura."""
    flecha(F(n, linea), x0, x0 + largo, y_centro)
    t = F(n, texto)
    anclar(t, "ctr")
    mover(t, x0 + largo + sep, y_centro - 0.20, FIN - (x0 + largo + sep), 0.40)


# ================================================================================================ en todo el deck
for n, d in D.items():
    for f in d.shapes:
        if not f.has_text_frame:
            continue
        for p in parrafos(f):
            fundir(p)
        if f.shape_type is not None and "TEXT_BOX" in str(f.shape_type) and not f.is_placeholder and f.width > H.EMU:
            sin_margenes(f)
        # el trazo de las tarjetas de figura, igual en todas (0.75 pt)
        ln = f._element.find(q("p:spPr")).find(q("a:ln"))
        if ln is not None and ln.get("w") and ln.find(q("a:solidFill")) is not None and not texto_de(parrafos(f)[0]).strip() and f.width > 2 * H.EMU:
            ln.set("w", "9525")

# ================================================================================================ 1 · portada
escribir(parrafos(F(1, 28))[2], "Laboratorio 5  ·  Larotonda  ·  FCEN, UBA  ·  2026")
cambiar(F(1, 28), "Matias D’angelo", "Matías D’Angelo")

# ================================================================================================ 2 · objetivos
for numero in (36, 37):
    quitar_parrafos_vacios(F(2, numero), antes_pt=13)
cambiar(F(2, 37), "se comporta cerca y lejos del origen?  ¿La trampa", "se comporta cerca y lejos del centro? ¿La trampa")
for p in parrafos(F(2, 37)):
    ultimo = p.findall(q("a:r"))[-1].find(q("a:t"))
    ultimo.text = ultimo.text.rstrip()
mover(F(2, 36), MX, 1.75, 11.83, 2.05)
mover(F(2, 37), MX, 4.20, 11.83, 2.05)
animar(D[2], [[F(2, 37)]])

# ================================================================================================ 4 · preparación
# las dos cifras, sobre una tarjeta de papel como la del texto (antes estaban sueltas sobre la madera)
papel = H.copy.deepcopy(F(4, 66)._element)
papel.find(".//" + q("p:cNvPr")).set("id", str(H.id_libre(D[4])))
papel.find(".//" + q("p:cNvPr")).set("name", "Tarjeta de las cifras")
F(4, 69)._element.addprevious(papel)
mover(D[4].shapes[[f._element for f in D[4].shapes].index(papel)], 10.33, 3.90, 2.50, 2.52)

# ================================================================================================ 5 · el microscopio
borrar(F(5, 84), F(5, 85), F(5, 86))                # el rótulo «Lente» (la línea, el punto y el texto)

# ================================================================================================ 5 y 17 · número de página sobre la foto oscura
for n in (5, 17):
    for f in D[n].shapes:
        if f.is_placeholder and "SLIDE_NUMBER" in str(f.placeholder_format.type):
            for e in f._element.iter(q("a:rPr"), q("a:endParaRPr")):
                for viejo in e.findall(q("a:solidFill")):
                    e.remove(viejo)
                relleno = H.etree.Element(q("a:solidFill"))
                H.etree.SubElement(relleno, q("a:srgbClr")).set("val", "F1EEE8")
                e.insert(0, relleno)
mover(F(17, 279), h=1.12)

# ================================================================================================ 7, 8, 9 · del video a la trayectoria
cambiar(F(7, 118), "dispareja", "despareja")
for n, numeros in ((7, (114, 116, 118)), (8, (131, 133, 135)), (9, (149, 151))):          # epígrafes a la izquierda, como en el resto
    for numero in numeros:
        alinear(parrafos(F(n, numero))[0], "l")
mover(F(8, 136), y=6.22)
animar(D[7], [[F(7, 121), F(7, 115), F(7, 116)], [F(7, 122), F(7, 117), F(7, 118)]])
cambiar(F(8, 133), "partícula: Las dos", "partícula: las dos")
animar(D[8], [[F(8, 139), F(8, 132), F(8, 133)], [F(8, 140), F(8, 134), F(8, 135)], [F(8, 136)]])
for numero in (149, 151, 153, 154):                 # los epígrafes, del ancho de su imagen
    mover(F(9, numero), w=4.60)
animar(D[9], [[F(9, 154), F(9, 150), F(9, 151)]])

# ================================================================================================ 11 · qué esperamos ver
d = D[11]
X0 = 5.65
borrar(F(11, 173), F(11, 176), F(11, 182), F(11, 178), F(11, 180), F(11, 181), F(11, 179))
# la tapa de la animación, rehecha con los ejes en la letra del cuerpo y a tamaño real (armado/caminata_al_azar.py)
cambiar_imagen(F(11, 170), os.path.join(PRES, "recursos", "portadas de video", "caminata_al_azar.jpg"))
mover(F(11, 171), X0, 1.75, FIN - X0, 0.65)
PT = 18
# fila A: la suma, la flecha con su aclaración y las dos consecuencias
ya = 3.12
suma = EC.poner(d, "s11_suma", X0, centro=ya, pt=PT)
x_fl = X0 + EC.tam("s11_suma", PT)[0] + 0.22
flecha(F(11, 174), x_fl, x_fl + 1.40, ya)
escribir(parrafos(F(11, 175))[0], "Considerando pasos i.i.d. en 2D")
sin_margenes(F(11, 175))
alinear(parrafos(F(11, 175))[0], "ctr")
mover(F(11, 175), x_fl, ya + 0.08, 1.40, 0.45)
x_ec = x_fl + 1.40 + 0.25
media = EC.poner(d, "s11_media", x_ec, base=ya - 0.20, pt=PT)
var = EC.poner(d, "s11_var", x_ec, base=ya + 0.38, pt=PT, hasta=FIN)
# fila B: caminata libre
yb = 4.22
libre = F(11, 177)
ps = parrafos(libre)
escribir(ps[0], "Caminata libre: los pasos tienen valor medio nulo")
for p in ps[1:]:
    p.getparent().remove(p)
anclar(libre, "ctr")
mover(libre, X0, yb - 0.20, 5.4, 0.40)
nulo = EC.poner(d, "s11_nulo", X0 + ancho_texto("Caminata libre: los pasos tienen valor medio nulo", 15, negrita=True) + 0.25, base=base_centrada(yb, 15, 1.0), pt=PT)
# filas C y D: el coeficiente de difusión y el retardo
yc = 4.82
frase = cuadro_de_texto(d, "A partir de la varianza", X0, yc, FIN - X0, 0.35, "A partir de la varianza de cada paso se define el coeficiente de difusión", pt=15)
yd = 5.62                                            # línea de base de la fila D
ec_D = EC.poner(d, "s11_D", X0, base=yd, pt=PT)
x_y = X0 + EC.tam("s11_D", PT)[0] + 0.30
y_el = cuadro_de_texto(d, "y el tiempo de retardo", x_y, yd - 0.372 * 15 / 72 - 0.20, 2.4, 0.40, "y el tiempo de retardo", pt=15, ancla="ctr", lin=100)
ec_tau = EC.poner(d, "s11_tau", x_y + ancho_texto("y el tiempo de retardo", 15) + 0.30, base=yd, pt=PT)
# fila E: el desplazamiento cuadrático medio
msd = EC.poner(d, "s11_msd", X0, base=6.45, pt=PT, hasta=FIN)
animar(d, [[suma, F(11, 174), F(11, 175), media, var], [libre, nulo], [frase, ec_D, y_el, ec_tau], [msd]])

# ================================================================================================ 12 · la deriva
d = D[12]
borrar(F(12, 193), F(12, 194), F(12, 195), F(12, 197))
escribir(parrafos(F(12, 196))[0], "El líquido se mueve con\nvelocidad macroscópica")
mover(F(12, 196), MX, 1.80, 3.6, 0.65)
vd = EC.poner(d, "s12_vd", MX + ancho_texto("velocidad macroscópica ", 16) + 0.03, base=base_texto(1.80, 16, 1.0, linea=1), pt=19)
flecha(F(12, 198), 3.80, 4.40, 2.12)
ec1 = EC.poner(d, "s12_media", 4.70, base=1.99, pt=19)
ec2 = EC.poner(d, "s12_msd", 4.70, base=2.50, pt=19, hasta=FIN)
mover(F(12, 199), MX, 2.80, 11.83, 0.60)
ALTO12 = 2.30
tarjeta_con_figura(12, 190, 191, "con_y_sin_deriva", MX, 3.52, 5.37, ALTO12)
tarjeta_con_figura(12, 200, 201, "msd_con_y_sin_deriva", C2, 3.52, 5.37, ALTO12)
for numero, x in ((202, MX), (203, C2)):
    alinear(parrafos(F(12, numero))[0], "l")
    mover(F(12, numero), x, 3.52 + ALTO12 + 2 * MARGEN + 0.12, COL, 0.60)
animar(d, [[F(12, 199), F(12, 190), F(12, 191), F(12, 202)], [F(12, 200), F(12, 201), F(12, 203)]])

# ================================================================================================ 13 · ¿es browniano? (1)
d = D[13]
borrar(F(13, 214), F(13, 216), F(13, 220), F(13, 223))
escribir(parrafos(F(13, 213))[0], "1)  Veamos la dependencia del MSD con $\\tau$: habiendo restado la deriva, debería ser una recta de pendiente $4D$.")
mover(F(13, 213), MX, 1.80, 11.83, 0.35)
mover(F(13, 215), MX, 2.40, 2.30, 0.65)
flecha(F(13, 217), 3.15, 3.75, 2.40 + 0.31)
mover(F(13, 218), 3.95, 2.40, COL + MX - 3.95, 1.25)
escribir(parrafos(F(13, 227))[0], "Para cada $\\tau$, se calcula el MSD de cada partícula y se promedia con el de partículas de su mismo tamaño.")
alinear(parrafos(F(13, 227))[0], "l")
interlineado(F(13, 227), 100)                        # en cada diapositiva, todo el cuerpo con el mismo interlineado
mover(F(13, 227), C2, 2.40, COL, 0.65)
# los tamaños: los radios aparentes con que se separan las clases en el análisis (todas_D_por_clase.csv)
y = 3.70
escribir(parrafos(F(13, 221))[0], "Radio aparente de cada tamaño:")
mover(F(13, 221), MX, y, COL, 0.35)
radios = F(13, 224)                                  # (era la lista de los α: se sacaron)
for p, (nombre, valor) in zip(parrafos(radios), (("Grandes", "de 1.6 a 2.1 µm"), ("Medianas", "de 1.2 a 1.6 µm"), ("Chicas", "menos de 1.2 µm"))):
    escribir(p, "%s: %s" % (nombre, valor))
mover(radios, MX + 0.30, y + 0.38, 5.0, 0.90)
# el ajuste lineal directo. Los D son los de todas_D_por_clase.csv (muestra del 12/11: promedio entre partículas ±
# dispersión / √n), que son los de las rectas de la figura de al lado
y = 5.25
borrar(F(13, 222))
mover(F(13, 219), MX, y, 4.2, 0.35)
ajuste = EC.poner(d, "s13_ajuste", MX + ancho_texto("Ajustamos cada set de datos con ", 16) + 0.05, base=base_texto(y, 16, 1.0), pt=18)
difus = F(13, 226)
for p, (nombre, valor) in zip(parrafos(difus), (("Grandes", "(0.076 ± 0.002)"), ("Medianas", "(0.117 ± 0.012)"), ("Chicas", "(0.258 ± 0.021)"))):
    escribir(p, "%s: $D$ = %s µm²/s" % (nombre, valor))
mover(difus, MX + 0.30, y + 0.40, 5.0, 0.90)
tarjeta_con_figura(13, 211, 225, "msd_promedio", C2, 3.35, 5.37, 3.06)
animar(d, [[F(13, 215), F(13, 217), F(13, 218), F(13, 221), radios, F(13, 227), F(13, 211), F(13, 225)], [F(13, 219), ajuste, difus]])

# ================================================================================================ 14 · Stokes–Einstein
d = D[14]
borrar(F(14, 239))
stokes = EC.poner(d, "s14_stokes", MX, centro=2.12, pt=20)
# sin afirmar que la diferencia entre el radio que se ve y el real es por la difracción
cuerpo14 = H.copy.deepcopy(parrafos(F(14, 240))[0].findall(q("a:r"))[0])
escribir(parrafos(F(14, 240))[0], "El radio con que se ven las partículas en la imagen no es necesariamente el real. Al radio aparente $R_{\\mathrm{ap}}$ le restamos un borde $\\delta$.")
mover(F(14, 240), MX, 2.72, COL, 0.92)
escribir(parrafos(F(14, 241))[0], "Así, $1/D$ es una recta en el radio aparente: la pendiente da $\\eta$ y el corte con el eje, $\\delta$.")
mover(F(14, 241), MX, 3.80, COL, 0.62)
# los dos resultados, en una frase con la letra del cuerpo (eran dos cifras grandes con su epígrafe)
borrar(F(14, 242), F(14, 238), F(14, 244))
resultado = F(14, 243)
escribir(parrafos(resultado)[0], "Obtuvimos $\\eta$ = 2.2 ± 0.1 mPa·s y $\\delta$ = 0.49 ± 0.05 µm\n(agua a 23 °C: 0.94 mPa·s).", plantilla=cuerpo14)
alinear(parrafos(resultado)[0], "l")
mover(resultado, MX, 4.58, COL, 0.62)
for numero in (240, 241, 243, 236):
    interlineado(F(14, numero), 115)
tarjeta_con_figura(14, 235, 245, "viscosidad_stokes_einstein", C2, 1.75, 5.37, 3.48)
cambiar(F(14, 236), "los grandes el promedio", "los grandes, el promedio")
alinear(parrafos(F(14, 236))[0], "l")
mover(F(14, 236), C2, 5.70, COL, 0.95)
animar(d, [[F(14, 241), F(14, 235), F(14, 245), F(14, 236)], [resultado]])

# ================================================================================================ 15 · ¿es browniano? (2)
d = D[15]
borrar(F(15, 257), F(15, 259))
ps = parrafos(F(15, 256))
escribir(ps[0], "2)  Veamos la distribución de pasos para un $\\Delta t$ de un frame; debería ser una gaussiana:")
ps[1].getparent().remove(ps[1])
mover(F(15, 256), MX, 1.80, COL, 0.65)
for numero in (253, 256, 258, 263, 264):
    interlineado(F(15, numero), 100)
gauss = EC.poner(d, "s15_gauss", C2, centro=2.12, pt=18)
escribir(parrafos(F(15, 258))[0], "Como la varianza depende de $D$, normalizamos los desplazamientos de cada partícula por su desviación estándar.")
mover(F(15, 258), MX, 2.52, COL, 0.92)
escribir(parrafos(F(15, 263))[0], "Comparamos los desplazamientos en cada dirección.")      # (un solo «:» en la diapositiva: el que lleva a la ecuación)
mover(F(15, 263), C2, 2.52, COL, 0.62)
ALTO15, Y15 = 2.15, 3.52
tarjeta_con_figura(15, 260, 261, "histograma_pasos", MX, Y15, 5.37, ALTO15, arriba=0.10)
tarjeta_con_figura(15, 252, 262, "pasos_en_x_y", C2, Y15, 5.37, ALTO15, arriba=0.10)
cambiar(F(15, 253), "una mayor sobreestimación", "una sobreestimación")
for numero, x in ((253, MX), (264, C2)):
    alinear(parrafos(F(15, numero))[0], "l")
    mover(F(15, numero), x, Y15 + ALTO15 + 0.20 + 0.12, COL, 0.92)
animar(d, [[F(15, 258), F(15, 260), F(15, 261), F(15, 253)], [F(15, 263), F(15, 252), F(15, 262), F(15, 264)]])

# ================================================================================================ 18 · la fuerza de la luz
d = D[18]
cambiar(F(18, 318), "dieléctrica, genera", "dieléctrica y genera")
t = F(18, 319)
# los tres párrafos (2, 3 y 3 renglones), con la misma separación entre uno y otro: el primero arranca arriba de la
# tarjeta de las figuras (1.75 in) y el último termina abajo (6.40 in)
PASO18 = 1.149 * 1.15 * 16 / 72                      # de un renglón al siguiente
SEP18 = (6.35 - base_texto(1.75, 16, 1.15, linea=1) - 4 * PASO18) / 2      # de la última línea de un párrafo a la primera del otro
quitar_parrafos_vacios(t, antes_pt=(SEP18 - PASO18) * 72)
escribir(parrafos(t)[1], "Independientemente de eso, cerca del centro lo aproximamos como un potencial armónico\n$U(x) = \\kappa x^2/2$.")     # en renglón propio: así corta igual en el pptx y en la página
for forma in (F(18, 318), t):
    interlineado(forma, 115)
y2 = base_texto(1.75, 16, 1.15, linea=1) + SEP18 - (base_texto(0, 16, 1.15))
mover(t, C2, y2, COL, 6.45 - y2)
animar(d, [[F(18, 322), (t, 0)], [(t, 1)]])

# ================================================================================================ 19 · browniano en un potencial
d = D[19]
borrar(F(19, 330), F(19, 331), F(19, 333))
XE = 7.45
mover(F(19, 335), 7.15, 1.75, 5.43, 0.35)
langevin = EC.poner(d, "s19_langevin", XE, base=2.48, pt=17)
escribir(parrafos(F(19, 336))[0], "Probabilidad de un desplazamiento en un $\\Delta t$:")
mover(F(19, 336), 7.15, 2.88, 5.43, 0.35)
paso = EC.poner(d, "s19_paso", XE, centro=3.62, pt=17, hasta=FIN)
ec_a = EC.poner(d, "s19_a", XE, base=4.32, pt=17)
mover(F(19, 337), 7.15, 4.62, 5.43, 0.62)
boltz = EC.poner(d, "s19_boltzmann", XE, centro=5.66, pt=17)
escribir(parrafos(F(19, 338))[0], "La distribución de pasos y posiciones nos da $\\kappa$.")
flecha(F(19, 339), 7.15, 7.65, 6.42)
anclar(F(19, 338), "ctr")
mover(F(19, 338), 7.80, 6.22, FIN - 7.80 + 0.10, 0.40)
animar(d, [[F(19, 336), paso, ec_a], [F(19, 337), boltz], [F(19, 339), F(19, 338)]])

# ================================================================================================ 21 · cerca del centro
d = D[21]
t = F(21, 357)
ps = parrafos(t)
plantilla = ps[2].findall(q("a:r"))[0]
escribir(ps[0], "Cerca del centro la trampa es armónica: la caracteriza su rigidez $\\kappa$.", plantilla=plantilla)
escribir(ps[1], "Se midió el movimiento de la partícula en la trampa.", plantilla=plantilla)
quitar_parrafos_vacios(t, antes_pt=16)                # (sin apariciones: se ve todo junto)

# ================================================================================================ 22 · cómo se ajusta una distribución
d = D[22]
borrar(F(22, 374), F(22, 393))
escribir(parrafos(F(22, 373))[0], "Queremos encontrar los parámetros óptimos $\\theta$ para $P(x \\mid \\theta)$ dadas las observaciones $x_i$.")
mover(F(22, 373), MX, 1.75, 11.83, 0.42)
escribir(parrafos(F(22, 378))[0], "Contar en bines $\\Delta x$ y ajustar por cuadrados mínimos.")
escribir(parrafos(F(22, 386))[0], "Elegir el $\\theta$ que maximiza $\\mathcal{L}$, la probabilidad de obtener lo medido.")
borrar(F(22, 379), F(22, 387), F(22, 388))
ec_h = EC.poner(d, "s22_hist_linea", MX, base=3.47, pt=17)
ec_L = EC.poner(d, "s22_L_linea", C2, base=3.47, pt=17)
ec_arg = EC.poner(d, "s22_arg_linea", 9.77, base=3.47, pt=17)
for tarjeta, figura, archivo, x in ((380, 381, "histograma_segun_bines", MX), (389, 390, "verosimilitud_sin_bines", C2)):
    cambiar_imagen(F(22, figura), os.path.join(FIGURAS, archivo + ".png"))
    mover(F(22, tarjeta), x, 3.66, COL, 2.00)
    mover(F(22, figura), x + MARGEN, 3.66 + 0.075, 5.37, 1.85)
ps = parrafos(F(22, 382))
escribir(ps[0], "**−**  Depende de los bines, por ej., $\\sigma$ = 44.7 o 38.3 nm.", plantilla=ps[0].findall(q("a:r"))[1])
ps = parrafos(F(22, 391))
escribir(ps[0], "**+**  Independiente de cualquier elección de bines.", plantilla=ps[0].findall(q("a:r"))[1])
escribir(ps[1], "**+**  Se usa toda la información de los datos.", plantilla=ps[1].findall(q("a:r"))[1])
escribir(ps[2], "**+**  El error sale de la curvatura: $\\sigma_{\\theta}^2 \\approx -1/(\\partial^2 \\ln \\mathcal{L}/\\partial \\theta^2)$.", plantilla=ps[2].findall(q("a:r"))[1])
escribir(ps[3], "**−**  No ajusta los puntos mostrados en un histograma.", plantilla=ps[3].findall(q("a:r"))[1])
for numero in (382, 391):
    quitar_parrafos_vacios(F(22, numero))
    mover(F(22, numero), y=5.78)
# el rótulo, el título y el número eran cuadros de texto sueltos: pasan a ser los marcadores del diseño, como en las demás
for numero, marcador in ((371, {"idx": "1", "type": "body"}), (372, {"type": "title"}), (392, {"idx": "4294967295", "type": "sldNum"})):
    ph = H.etree.SubElement(F(22, numero)._element.find(".//" + q("p:nvPr")), q("p:ph"))
    for k, v in marcador.items():
        ph.set(k, v)
izq = [F(22, n) for n in (375, 376, 377, 378, 380, 381, 382)] + [ec_h]
der = [F(22, n) for n in (383, 384, 385, 386, 389, 390, 391)] + [ec_L, ec_arg]
animar(d, [izq, der])

# ================================================================================================ 23 · posiciones y pasos
d = D[23]
borrar(F(23, 404), F(23, 405))
ec_p = EC.poner(d, "s23_paso_linea", MX, base=2.05, pt=15, hasta=MX + COL)
ec_b = EC.poner(d, "s23_boltzmann_linea", C2, base=2.05, pt=15, hasta=FIN)
escribir(parrafos(F(23, 408))[0], "En todos los casos los $\\kappa$ de ambos métodos son indistinguibles.")
ps = parrafos(F(23, 409))
escribir(ps[0], "Es de $10^{7}$ a $10^{76}$ veces más probable en el pozo armónico que libre.")
quitar_parrafos_vacios(F(23, 409))
mover(F(23, 408), MX, 5.85, 11.83, 0.35)
mover(F(23, 409), MX, 6.30, 11.83, 0.35)
animar(d, [[ec_b, F(23, 401), F(23, 406)], [F(23, 408), F(23, 409)]])

# ================================================================================================ 24 · rigidez y potencia
d = D[24]
borrar(F(24, 421), F(24, 422))
ec_U = EC.poner(d, "s24_U_linea", MX, base=2.05, pt=16)
ec_k = EC.poner(d, "s24_k_linea", C2, base=2.05, pt=16)
cambiar_imagen(F(24, 426), os.path.join(FIGURAS, "rigidez_potencia_sin_ajuste.png"))      # solo los datos, sin las rectas de ajuste
# las dos frases, a todo el ancho y una debajo de la otra; aparecen después de las dos figuras: primero la de x e y,
# después la de los ajustes
alinear(parrafos(F(24, 424))[0], "l")
for numero in (423, 424, 425):
    interlineado(F(24, numero), 100)
    anclar(F(24, numero), "ctr")
Y24 = 5.95
largo = ancho_texto("Las rigideces en x e y son indistinguibles.", 16)
mover(F(24, 423), MX, Y24 - 0.20, largo + 0.20, 0.40)
con_flecha(24, 427, 425, Y24, x0=MX + largo + 0.30)
mover(F(24, 424), MX, 6.45 - 0.20, 11.83, 0.40)
animar(d, [[ec_k, F(24, 419), F(24, 426)], [F(24, 423), F(24, 427), F(24, 425)], [F(24, 424)]])

# ================================================================================================ 25 · lejos del centro
d = D[25]
escribir(parrafos(F(25, 434))[0], "Forma del pozo lejos del centro: desplazar la platina y ver el retorno")
escribir(parrafos(F(25, 437))[0], "Movemos la platina ≈ 5 µm en ≈ 0.5 s.")
escribir(parrafos(F(25, 440))[0], "Si despreciamos la inercia de la partícula, en cada instante la fuerza de la trampa iguala al rozamiento.")
borrar(F(25, 441))
for numero, y in ((439, 2.30), (440, 2.34), (444, 3.90), (438, 4.72), (442, 4.76)):         # la misma separación entre los tres pasos
    mover(F(25, numero), y=y)
ec_F = EC.poner(d, "s25_F", 7.65, centro=3.57, pt=20, hasta=FIN)
escribir(parrafos(F(25, 442))[0], "Cada par de cuadros da la fuerza en una posición.")
animar(d, [[F(25, 439), F(25, 440), ec_F, F(25, 444)], [F(25, 438), F(25, 442)]])

# ================================================================================================ 26 · el pozo completo
d = D[26]
t = F(26, 456)
quitar_parrafos_vacios(t, antes_pt=12)
cambiar(t, "menos profundo, puede ser", "menos profundo; puede ser")
mover(t, MX, 5.72, 11.83, 1.10)
animar(d, [[F(26, 453), F(26, 458)], [(t, 0)], [(t, 1)]])

# ================================================================================================ 27 · resultados del ajuste
d = D[27]
VALORES = ((468, 469, "1.96", "x", ("1.38 ± 0.09", "531 ± 52", "0.96 ± 0.08")),
           (470, 471, "1.87", "x", ("1.05 ± 0.06", "470 ± 36", "1.11 ± 0.06")),
           (472, 473, "1.87", "y", ("0.94 ± 0.07", "359 ± 35", "0.95 ± 0.06")))
for (valores, encabezado, radio, eje, (w, u, fm)), x in zip(VALORES, (MX, 4.82, 8.88)):
    ps = parrafos(F(27, valores))
    play = ps[0].findall(q("a:r"))[1]
    escribir(ps[0], "$w$ = %s µm" % w, plantilla=play)
    escribir(ps[1], "$U_0$ = %s $k_B T$" % u, plantilla=play)
    escribir(ps[2], "$F_{\\mathrm{max}}$ = %s pN" % fm, plantilla=play)
    quitar_parrafos_vacios(F(27, valores))
    anclar(F(27, valores), "t")
    mover(F(27, valores), x, 2.20, 3.70, 1.10)
    ps = parrafos(F(27, encabezado))
    escribir(ps[0], "$R_{\\mathrm{ap}}$ = %s µm (%s)" % (radio, eje))
    quitar_parrafos_vacios(F(27, encabezado))
    mover(F(27, encabezado), x, 1.78, 3.70, 0.32)
escribir(parrafos(F(27, 467))[0], "Los anchos en x e y de la misma partícula son indistinguibles; el de la más grande es más ancho.")
escribir(parrafos(F(27, 474))[0], "Las profundidades en x se solapan; la de y es menor, pero puede ser un artefacto de fuerzas repulsivas espurias.")
mover(F(27, 467), MX, 3.75, 11.83, 0.35)
mover(F(27, 474), MX, 4.35, 11.83, 0.35)
con_flecha(27, 477, 475, 5.10)
mover(F(27, 476), MX, 5.65, 11.83, 0.35)
animar(d, [[F(27, 467), F(27, 474), F(27, 477), F(27, 475), F(27, 476)]])         # todo el texto con un solo clic

# ================================================================================================ 28 · conclusiones
d = D[28]
t = F(28, 486)
quitar_parrafos_vacios(t, antes_pt=15)
ps = parrafos(t)
fuerza = H.copy.deepcopy(ps[-1])                        # la fuerza máxima, al final
ps[-1].addnext(fuerza)
escribir(fuerza, "La fuerza máxima de la trampa es $F_{\\mathrm{max}}$ ≈ 1 pN.")
cambiar(t, "Ni cerca ni lejos hay evidencia de anisotropía", "No hay evidencia de anisotropía")
cambiar(t, "fue efectivo, con resolución subpíxel, pero ciertas mediciones requieren",
        "fue efectivo: el centro se determina bien, con resolución subpíxel, pero el radio cuesta más. Ciertas mediciones requieren")
ps = parrafos(t)
for p in ps:
    alinear(p, "l")
    p.find(q("a:pPr")).set("marL", "320040")           # la viñeta en el margen (0.75 in) y el texto a 0.35 in
    p.find(q("a:pPr")).set("indent", "-320040")
cambiar(t, "con el de la partícula falta estadística.", "con el de la partícula; falta estadística.")
cambiar(t, "pasos gaussianos.", "pasos gaussianos. El coeficiente de difusión depende del radio.")
# cerca y lejos del centro, en una sola conclusión (eran dos)
escribir(ps[2], "Cerca del centro se combina movimiento browniano con un potencial armónico de la trampa, cuya rigidez aumenta con la potencia; "
                "lejos del centro una gaussiana aproxima bien el pozo pero no sigue bien la cola. Mejor resolución temporal y control del motor darían más confianza.")
ps[3].getparent().remove(ps[3])
ps = parrafos(t)
for p in ps:
    ultimo = p.findall(q("a:r"))[-1].find(q("a:t"))
    ultimo.text = ultimo.text.rstrip()
mover(t, MX, 1.75, 11.83, 4.60)
animar(d, [[(t, k)] for k in range(1, len(ps))])

# ================================================================================================ 29 · cierre
borrar(F(29, 495))

# ================================================================================================ guardar
pres.save(SALIDA)
json.dump(dict(sorted(H.EN_LINEA.items())), open(os.path.join(PRES, "html", "mates_en_linea.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("escrita", os.path.basename(SALIDA), "·", len(ECUACIONES), "ecuaciones sueltas,", len(H.EN_LINEA), "fórmulas en línea")
