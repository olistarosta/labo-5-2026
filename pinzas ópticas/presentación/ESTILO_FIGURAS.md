# Estilo de las figuras de la presentación

Los gráficos de datos de la presentación de pinzas ópticas. Es una variante de
[`ESTILO_FIGURAS.md`](../../ESTILO_FIGURAS.md) (la guía de los informes) para que las
figuras se vean como parte de la diapositiva: mismo papel, misma tinta, misma letra.
Vale solo para lo que está en `presentación/`; las figuras del análisis y de los informes
siguen la guía de la raíz.

Todo lo que dice acá está en código en [`armado/estilo_presentacion.py`](armado/estilo_presentacion.py),
y las figuras se hacen con [`armado/figuras_presentacion.py`](armado/figuras_presentacion.py),
una función por figura, leyendo las tablas de `<objetivo>/resultados/`.

## Qué se mantiene de la guía de los informes

- Punto decimal (`0.83`).
- Datos con barra de error y sin unir con líneas; el ajuste es una curva fina detrás de los puntos.
- Cada serie tiene su color **y** su marcador.
- Los datos que no entran en el ajuste van con el color de su serie y el marcador hueco.
- Ejes con magnitud y unidad entre corchetes: `Potencia real P [mW]`.
- Sin título, sin parámetros del ajuste, sin $\chi^2$ en la figura: eso va en la diapositiva o en las notas.
- Un solo eje $y$.

## Qué cambia

| | Informes | Presentación |
|---|---|---|
| Fondo | gris de seaborn, grilla blanca | transparente (se apoya en la tarjeta clara de la diapositiva), grilla gris muy tenue |
| Letra | serif genérica, 14 pt | Sitka, la de las diapositivas: 12 pt en los ejes, 11 pt en marcas y leyenda |
| Marco | sin marco | marco fino completo, gris |
| Colores | verde azulado y coral | la paleta de abajo |
| Ajuste | gris pizarra `#264653`, 2 pt | tinta `#1C222B`, 1.6 pt |
| Leyenda | recuadro blanco | sin recuadro; si no entra sin tapar datos, va arriba, fuera de los ejes |
| Tamaño | 8 × 4.5 pulgadas | **el tamaño con que va en la diapositiva**, así los 12 pt se ven de 12 pt |
| Archivos | `.pdf` y `.png` | `.png` a 300 dpi con fondo transparente (el que usa el pptx) y `.svg` (para la versión HTML) |

## Colores

| Uso | Color | Hex |
|---|---|---|
| Texto, ajustes y curvas teóricas | tinta | `#1C222B` |
| Marco y marcas de los ejes | gris | `#525B66` |
| Grilla | gris claro | `#D5D2CC` |
| Serie 1 | azul | `#1D5E94` |
| Serie 2 | ocre | `#C27A12` |
| Serie 3 | verde | `#3F9A6A` |
| Serie 4 | rosa | `#D9779F` |
| Reservado: el láser o la trampa | rojo | `#D83A2B` |

- Las series se usan siempre en ese orden, con los marcadores `o`, `D`, `s`, `^`.
- Los cuatro colores se probaron juntos, todos contra todos: se distinguen también con
  daltonismo (protanopía y deuteranopía). El rosa contrasta poco con el fondo: nunca va
  sin leyenda o rótulo.
- Más de cuatro series no entran en una figura: se separa en dos.
- Hay dos colores más, violeta `#7A5BA6` y turquesa `#2E9BB0`, **solo de adorno**: para cuando el color no
  identifica nada (trayectorias sueltas, cada una en su casilla). No se usan como quinta y sexta serie.
- El rojo no es un color de serie. En toda la presentación el rojo es el láser.

## Marcas

```python
import estilo_presentacion as E
E.aplicar()
fig, ax = E.figura(7.3, 4.2)                                   # pulgadas, como va en la diapositiva
ax.plot(x_fit, y_fit, **E.AJUSTE, label="Ajuste lineal")       # tinta, 1.6 pt, detrás
ax.errorbar(x, y, dy, fmt="o", color=E.AZUL, label="...", **E.PUNTOS)
E.guardar(fig, "1 - movimiento browniano/msd_promedio")        # .png y .svg en recursos/figuras/
```

- Los puntos llevan un borde claro fino, para que se separen cuando se pisan.
- Barras de error finas, sin topes.
- Nubes de muchos puntos (una medición por cuadro, cada partícula): marcadores chicos, sin borde.
- Una serie en el tiempo o una trayectoria sí se dibuja con línea.
- Varias trayectorias no se superponen desde un mismo origen (queda un ovillo): cada una va en su casilla y de un color, todas a la misma escala, con una barra de escala en lugar de ejes.
- Barras de histograma angostas, con aire entre una y otra.

## Las figuras que hay

| Figura | Tabla de la que sale |
|---|---|
| `quieta_en_el_tiempo` | `resolucion_quietas.csv` y las trayectorias de BARRIDO 1 |
| `trayectorias_libres` | `todas_particulas.csv` y las trayectorias de BROWNIANO 2 y LASER 5 (seis partículas libres nominales, 60 cuadros de cada una, sin su deriva, cada una en su casilla y de un color) |
| `msd_promedio` | `todas_msd_promedio.csv` |
| `histograma_pasos` | `todas_histograma_pasos.csv` |
| `D_vs_radio` | `todas_particulas.csv`, `todas_D_vs_radio_franjas.csv`, `todas_D_vs_radio_ajustes.csv` |
| `histograma_posiciones` | `potencia_histograma_LASER_5_x_30mW.csv` |
| `potencial_cerca` | `ocho_potencial_BARRIDO_POTENCIAS_8_x.csv` |
| `rigidez_potencia` | `ocho_escalones.csv`, `ocho_ajustes.csv` |
| `cociente_acumulado` | `verosimilitud_pasos.csv` |
| `mapa_de_fuerza`, `pozo_de_potencial` | `pozo_mapa.csv`, `fuerza_en_pN.csv` |

Las que hace `figuras_presentacion.py` (van a `pinzas ópticas/figuras/`, con el tamaño del hueco que ocupan en el deck de Google Slides, `TAMANOS`, y con Arial o Liberation Sans donde no está Sitka, que es la letra del deck en Google Slides; cada ajuste va del color de sus datos):

| Figura | Tabla de la que sale |
|---|---|
| `simulacion_trampa` | ninguna: una trayectoria simulada de Ornstein–Uhlenbeck con κ y γ del barrido 8 a 4.85 mW (el centro de la trampa en rojo) |
| `trayectoria_libre`, `trayectoria_4_85_mW`, `trayectoria_2_31_mW`, `trayectoria_1_56_mW` (función `trayectorias_barrido_potencias`) | `potencia_cuadros_19-11.csv`, `ocho_escalones.csv` y las trayectorias de BARRIDO POTENCIAS 8: todas a la misma escala (ventana de 1.2 µm, grilla y barra de 0.2 µm): 24 s de la partícula atrapada en cada escalón (color de su serie, cruz roja en el centro de la trampa) y los primeros 3 s de la misma partícula con el láser apagado, sin su deriva (tinta; más tiempo no entra en la ventana). Casillas de 1.30 in |
| `posiciones_barrido_potencias` | `potencia_cuadros_19-11.csv`, `ocho_escalones.csv`, `ocho_potencial_BARRIDO_POTENCIAS_8_x.csv` (gaussiana de la parábola ajustada) |
| `potencial_barrido_potencias` | `ocho_potencial_BARRIDO_POTENCIAS_8_x.csv` |
| `pasos_barrido_potencias` | `potencia_cuadros_19-11.csv`, `ocho_escalones.csv`; escribe `presentacion_pasos_BARRIDO_POTENCIAS_8_x.csv` (ajuste de máxima verosimilitud) |
| `rigidez_potencia_barrido_8` | `ocho_escalones.csv` (barrido 8, ejes x e y, cada uno con su ajuste lineal por el origen, calculado en el script) |
| `mapa_de_fuerza_patadas`, `pozo_de_potencial_patadas` | `pozo_mapa_misma_cantidad.csv`, `pozo_potencial_misma_cantidad.csv`, `fuerza_en_pN.csv` (marcador: círculo horizontal, cuadrado vertical) |

Para agregar una: una función nueva en `figuras_presentacion.py`, con el tamaño que va a tener
en la diapositiva, y sumarla a la lista `FIGURAS` de abajo.
