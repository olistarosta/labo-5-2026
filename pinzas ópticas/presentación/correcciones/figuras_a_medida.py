"""Las figuras de datos de la versión final, hechas al tamaño exacto con que van en cada diapositiva y con la letra del
cuerpo (Arial), para que los números de los ejes se lean proyectados y todas las figuras se vean iguales.

Son las mismas funciones de armado/figuras_presentacion.py: acá solo se les cambia el tamaño, la letra y la carpeta de
salida (correcciones/figuras/). Las figuras del barrido de potencias y de las patadas no pasan por acá: ya están a
medida y en Arial (salen de armado/figuras_del_deck.py). La excepción es la rigidez contra la potencia de la
diapositiva 24, que va sin las rectas de ajuste: rigidez_potencia_sin_ajuste, acá abajo.

Uso (desde «pinzas ópticas/»):  python presentación/correcciones/figuras_a_medida.py [figura ...]
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "armado"))
import estilo_presentacion as E            # noqa: E402
import figuras_presentacion as F           # noqa: E402

# figura: (ancho, alto) en pulgadas, como va en la diapositiva; None = la figura ya trae su tamaño
MEDIDAS = {
    "con_y_sin_deriva": (5.37, 2.30),
    "msd_con_y_sin_deriva": (5.37, 2.30),
    "msd_promedio": (5.37, 3.06),
    "viscosidad_stokes_einstein": (5.37, 3.48),
    "histograma_pasos": (5.37, 2.15),
    "pasos_en_x_y": (5.37, 2.15),
    "histograma_segun_bines": None,
    "verosimilitud_sin_bines": None,
    "rigidez_potencia_sin_ajuste": None,
}
# rótulos de los ejes que a este tamaño no entran: se acortan
CORTOS = {
    "Paso de un cuadro / desvío estándar de la partícula": "Paso de un cuadro / desvío estándar",
}


def letra_del_cuerpo():
    E.aplicar()
    E.plt.rcParams.update({
        "font.family": ["Arial", "Liberation Sans", "DejaVu Sans"], "font.size": 11,
        "axes.labelsize": 11, "xtick.labelsize": 10, "ytick.labelsize": 10, "legend.fontsize": 9.5,
        "mathtext.fontset": "custom", "mathtext.rm": "Arial", "mathtext.it": "Arial:italic", "mathtext.default": "regular",
        "legend.labelspacing": 0.35, "legend.borderaxespad": 0.45,
    })


def rigidez_potencia_sin_ajuste():
    """Diapositiva 24: la rigidez contra la potencia del barrido 8, solo los datos (sin las rectas por el origen), con
    x en violeta e y en turquesa. Es la figura de armado/figuras_del_deck.py; va al lado de otra del deck, así que lleva
    su tamaño (5.37 x 3.00 in), su letra y sus cuerpos (Arial, 12 pt en los ejes y 11 pt en las marcas)."""
    import figuras_del_deck as FD
    E.aplicar_deck()
    E.plt.rcParams.update({"font.family": ["Arial", "Liberation Sans", "DejaVu Sans"], "mathtext.rm": "Arial", "mathtext.it": "Arial:italic"})
    FD.rigidez_potencia_barrido_8(5.37, 3.00, colores=(E.VIOLETA, E.TURQUESA), con_ajuste=False, nombre="rigidez_potencia_sin_ajuste")
    letra_del_cuerpo()


if __name__ == "__main__":
    letra_del_cuerpo()
    E.SALIDA = os.path.join(AQUI, "figuras")
    figura, guardar = E.figura, E.guardar

    def guardar_corto(fig, nombre):
        for ax in fig.axes:
            ax.set_xlabel(CORTOS.get(ax.get_xlabel(), ax.get_xlabel()))
        guardar(fig, os.path.basename(nombre))

    E.guardar = guardar_corto
    for nombre in (sys.argv[1:] or list(MEDIDAS)):
        medida = MEDIDAS[nombre]
        E.figura = (lambda w, h, m=medida: figura(*m)) if medida else figura
        (globals().get(nombre) or getattr(F, nombre))()
