# Presentación de pinzas ópticas

`PINZAS ÓPTICAS - boceto.pptx` es el boceto (30 diapositivas). Está pensado para completarlo a mano en PowerPoint y después pasarlo a HTML con animaciones.

## El hilo

1. **Desarrollo experimental:** el kit con el láser apagado (microscopio, cámara, motores), los vidrios limpios (sonicador; las muestras ya estaban preparadas), la muestra en su platina y lo que ve la cámara.
2. **Del video a la trayectoria:** el análisis de imagen en tres pasos (limpiar la imagen, encontrar las partículas, medir el centro y seguirlas), con los videos de cada etapa lado a lado sobre el mismo tramo.
3. **Movimiento browniano:** la partícula libre: seis trayectorias, cada una en su casilla y de un color, desplazamiento cuadrático medio, pasos gaussianos, difusión y arrastre.
4. **La pinza óptica:** se prende el láser. Una sola diapositiva con el camino del haz, y después la teoría.
5. **Caracterización de la trampa:** primero cerca del centro (barrido de potencia: cuánto tiembla, la forma del pozo, rigidez contra potencia, verosimilitud de la trayectoria) y después lejos (patadas: el pozo entero).

## Cómo está armada

- **El fondo es el laboratorio**, modelado en Blender: una mesada con el pizarrón, la heladerita con las muestras, la estación de preparación (sonicador, vidrios, muestras, micropipeta, piseta), el kit de pinzas ópticas sobre su mesa óptica y la computadora. Cada sección abre con la vista de su lugar.
- **Dos usos de cada vista:** nítida y a pantalla completa donde la escena importa (portada y separadores, con el título en una tarjeta; y las cuatro diapositivas del equipo, con rótulos: montaje, vidrios, muestra, camino del láser); desenfocada y lavada donde no (detrás de videos, figuras y texto). Cuánto se desenfoca y se lava está en `DESENFOQUE` y `LAVADO`, arriba de `laboratorio_revelado.py`.
- **El camino del láser** es el kit entero visto de frente con las carcasas de la columna y del periscopio transparentes (la «radiografía»): se ven los dos espejos a 45°, la placa dicroica dentro del cubo y la lente de tubo.
- **El haz está dibujado exagerado** (`haz_dibujado` en `laboratorio_blender.py`): el ancho sigue a las lentes (fino al salir, un punto en el foco de la de 20 mm, cinco veces más ancho después de la de 100 mm, un punto otra vez en la muestra) y la intensidad dibujada es potencia sobre área, con una pérdida en cada espejo. En el aire no se vería.
- **El kit** sigue las fotos y la lista de componentes de Thorlabs (EDU-OT3). Los materiales y la luz siguen la `MESA OPTICA` de TouchDesigner: mesa negra con agujeros M6 cada 25 mm, aluminio anodizado negro, postes de acero, luz suave.
- **El pizarrón y la pantalla** son texturas (`texturas_laboratorio.py`): la física de la charla en tiza, y una ventana al estilo de ThorCam con un cuadro real de la cámara y dos resultados del análisis.
- **Videos:** recortes de los videos reales (atrapada, patadas, barrido de potencia), en grises (canal verde) con el láser en rojo y la trayectoria medida encima. Están en `C:\datos_pinzas\PRESENTACION\` (no en el repo) y embebidos en el pptx.
- **Los ocho videos del análisis de imagen** (`pasos.py`) se hacen con los bloques reales de la conversión (`TouchDesigner/bloques`) y los parámetros de `datos/BROWNIANO 2/parametros.json`. El tramo (cuadros 1800 a 2039) y el recorte están elegidos para que las cuatro partículas que se ven estén solas todo el tiempo. Para el paso 2 hay tres: una partícula ampliada en la imagen de trabajo (un anillo) con el corte de brillo por su centro, la misma después del realce (una montaña) y el realce del campo entero con un punto en cada detección. El radio no sale de la detección: se mide después, alrededor del centro fino, y por eso el círculo aparece recién en el video del centro (paso 3), junto con las direcciones del gradiente de brillo que se cruzan en el centro.
- **Figuras:** rehechas desde las tablas de resultados del análisis (`<objetivo>/resultados/*.csv`) con un estilo propio, a tono con las diapositivas. El estilo está escrito en [`ESTILO_FIGURAS.md`](ESTILO_FIGURAS.md) y en código en `armado/estilo_presentacion.py`. Están en `recursos/figuras/`, en PNG (para el pptx) y SVG (para la versión HTML).
- **Ventanas de 9 µm** (`recursos/ventanas/`): trayectorias medidas, siempre a la misma escala. Libre llena la ventana; atrapada es un punto.
- **Colores:** papel `E9E6E0`, tinta `1C222B`, rojo del láser `D83A2B`. En el laboratorio: pared gris, mesada de roble con barniz mate (con brillo espejaba lo que tiene apoyado), plásticos apagados. Una sola familia tipográfica, Sitka (viene con Windows), y Cambria Math en las ecuaciones.
- **Notas del orador:** en cada diapositiva dicen de dónde sale cada número y qué falta completar.

## Para rehacer algo

Desde `pinzas ópticas/`, en este orden (cada script explica arriba qué hace):

| Qué | Comando |
|---|---|
| Trayectorias que usan las ventanas | `python presentación/armado/datos_particula.py` |
| Texturas del pizarrón y de la pantalla | `python presentación/armado/texturas_laboratorio.py` |
| El laboratorio (una vista, o `todas`) | `blender -b --factory-startup -P presentación/armado/laboratorio_blender.py -- todas --calidad final` y después `python presentación/armado/laboratorio_revelado.py` |
| Clips de video | `python presentación/armado/clips.py` |
| Clips del análisis de imagen | `python presentación/armado/pasos.py` (con `--prueba CARPETA` saca tres cuadros de cada uno en PNG, sin hacer los videos) |
| Tapas de los videos | `python presentación/armado/miniaturas.py` |
| Figuras (todas, o una sola pasando el nombre de su función) | `python presentación/armado/figuras_presentacion.py` |
| Ventanas de 9 µm | `python presentación/armado/ventanas.py` |
| Esquema de la trampa | `python presentación/armado/esquemas.py` |
| El pptx | `bun presentación/armado/armar.js` con `PPTXGENJS` apuntando a una instalación de pptxgenjs |

Los `.pptx` no están en el repositorio (pesan unos 37 MB cada uno por los videos embebidos; están en `.gitignore`): se arman con `armar.js` o se comparten por fuera.

`armar.js` pisa el pptx. Si ya lo editaste a mano, no lo corras encima: con la variable `SALIDA` escribe en otro archivo (`SALIDA="…/boceto v8.pptx" bun presentación/armado/armar.js`).

Las vistas de la cámara están en `VISTAS`, arriba de `laboratorio_blender.py`. Si se cambia una de las vistas nítidas (`kit`, `preparacion`, `muestra`, `radiografia`) hay que volver a ubicar los rótulos de `armado/rotulos_kit.json`, que están en pulgadas sobre la diapositiva.
