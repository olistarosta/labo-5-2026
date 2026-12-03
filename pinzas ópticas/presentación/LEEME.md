# Presentación de pinzas ópticas

La presentación se edita en Drive (desde el 1/12): ahí está la versión que vale. `armado/armar.js` arma el boceto completo (33 diapositivas; empieza con la portada y una diapositiva de objetivos) y también una diapositiva suelta, que es como se entrega cada cambio para pegarlo en Drive. Para presentar se pasa a HTML con animaciones (abajo, «La versión HTML»).

## El hilo

1. **Desarrollo experimental:** el microscopio solo (la columna: cámara, lente de tubo, objetivo, muestra y LED), los vidrios limpios (sonicador; las muestras ya estaban preparadas) y lo que ve la cámara.
2. **Del video a la trayectoria:** el análisis de imagen en tres pasos (limpiar la imagen, encontrar las partículas, medir el centro y seguirlas), con los videos de cada etapa lado a lado sobre el mismo tramo.
3. **Movimiento browniano:** la partícula libre: una animación de doce trayectorias que salen del mismo punto y se abren, el browniano con deriva (teoría y una trayectoria con y sin la deriva), desplazamiento cuadrático medio, pasos gaussianos, difusión y arrastre.
4. **La pinza óptica:** se prende el láser. Una sola diapositiva con el camino del haz, la platina con motores y los controladores; por qué atrapa; la partícula atrapada; y la teoría del browniano en un potencial.
5. **Caracterización de la trampa:** primero cerca del centro (barrido de potencia: cuánto tiembla, la forma del pozo, rigidez contra potencia, cómo se ajusta una distribución de probabilidad —histograma contra máxima verosimilitud— y qué dice la verosimilitud de la trayectoria) y después lejos (patadas: el pozo entero).

## Cómo está armada

- **La portada y el cierre** no son renders: son las trayectorias medidas de una grabación (`LASER 5`), dibujadas con `tapas.py`. Las líneas azules son las microesferas libres arrastradas por el líquido; el punto rojo, la partícula atrapada. En el cierre el láser ya se apagó y se ve el camino de la partícula que se soltó. No llevan textos. Objetivos y conclusiones llevan esas mismas imágenes, lavadas.
- **El fondo del resto es el laboratorio**, modelado en Blender: una mesada con la heladerita con las muestras, la estación de preparación (sonicador, vidrios, muestras, micropipeta, piseta), el kit de pinzas ópticas sobre su mesa óptica y la computadora. Cada sección abre con la vista de su lugar.
- **Dos usos de cada vista:** nítida y a pantalla completa donde la escena importa (separadores, con el título en una tarjeta; y las dos del equipo a pantalla completa, con rótulos: vidrios y camino del láser). El microscopio va como una foto de la columna sola, rotulada, que ocupa la mitad derecha de la diapositiva a toda altura; desenfocada y lavada donde no (detrás de videos, figuras y texto). Cuánto se desenfoca y se lava está en `DESENFOQUE` y `LAVADO`, arriba de `laboratorio_revelado.py`.
- **El camino del láser** es el kit entero visto de frente con las carcasas de la columna y del periscopio transparentes (la «radiografía»): se ven los dos espejos a 45°, la placa dicroica dentro del cubo y la lente de tubo. La luz del LED va apenas insinuada: lo que importa ahí es el láser.
- **El haz está dibujado exagerado** (`haz_dibujado` en `laboratorio_blender.py`): el ancho sigue a las lentes (fino al salir, un punto en el foco de la de 20 mm, cinco veces más ancho después de la de 100 mm, un punto otra vez en la muestra) y la intensidad dibujada es potencia sobre área, con una pérdida en cada espejo. En el aire no se vería.
- **El kit** sigue las fotos y la lista de componentes de Thorlabs (EDU-OT3). Los materiales y la luz siguen la `MESA OPTICA` de TouchDesigner: mesa negra con agujeros M6 cada 25 mm, aluminio anodizado negro, postes de acero, luz suave.
- **La pantalla** es una textura (`texturas_laboratorio.py`): una ventana al estilo de ThorCam con un cuadro real de la cámara y dos resultados del análisis.
- **La sección del browniano** abre con una cubeta de vidrio con microesferas en suspensión, de muy cerca (vista `particulas`). Es una licencia: las de verdad miden 3 µm y la suspensión se ve lechosa; la cubeta solo existe en esa vista.
- **Videos:** recortes de los videos reales (atrapada, patadas, barrido de potencia), en grises (canal verde) con el láser en rojo y la trayectoria medida encima. El de la atrapada es de campo amplio: se ve a las libres irse con el líquido y a la atrapada quieta. Están en `C:\datos_pinzas\PRESENTACION\` (no en el repo) y embebidos en el pptx.
- **La caminata al azar** (`caminata_al_azar.py`) es una animación hecha con trayectorias medidas, no una simulación: doce microesferas libres, un minuto pasado seis veces más rápido, cada una de un color.
- **Los ocho videos del análisis de imagen** (`pasos.py`) se hacen con los bloques reales de la conversión (`TouchDesigner/bloques`) y los parámetros de `datos/BROWNIANO 2/parametros.json`. El tramo (cuadros 1800 a 2039) y el recorte están elegidos para que las cuatro partículas que se ven estén solas todo el tiempo. Para el paso 2 hay tres: una partícula ampliada en la imagen de trabajo (un anillo) con el corte de brillo por su centro, la misma después del realce (una montaña) y el realce del campo entero con un punto en cada detección. El radio no sale de la detección: se mide después, alrededor del centro fino, y por eso el círculo aparece recién en el video del centro (paso 3), junto con las direcciones del gradiente de brillo que se cruzan en el centro.
- **Figuras:** rehechas desde las tablas de resultados del análisis (`<objetivo>/resultados/*.csv`) con un estilo propio, a tono con las diapositivas. El estilo está escrito en [`ESTILO_FIGURAS.md`](ESTILO_FIGURAS.md) y en código en `armado/estilo_presentacion.py`. Están en `recursos/figuras/`, en PNG (para el pptx) y SVG (para la versión HTML).
- **Ventanas de 9 µm** (`recursos/ventanas/`): trayectorias medidas, siempre a la misma escala. Libre llena la ventana; atrapada es un punto.
- **Colores:** papel `E9E6E0`, tinta `1C222B`, rojo del láser `D83A2B`. En el laboratorio: pared gris, mesada de roble con barniz mate (con brillo espejaba lo que tiene apoyado), plásticos apagados. En las diapositivas, una sola familia tipográfica, Sitka (viene con Windows), y Cambria Math en las ecuaciones; en las figuras, DejaVu Serif, que viene con matplotlib y sale igual en Windows y en Linux.
- **Notas del orador:** en cada diapositiva dicen de dónde sale cada número y qué falta completar.

## Para rehacer algo

Desde `pinzas ópticas/`, en este orden (cada script explica arriba qué hace):

| Qué | Comando |
|---|---|
| Trayectorias que usan las ventanas | `python presentación/armado/datos_particula.py` |
| Texturas de la pantalla y de las etiquetas | `python presentación/armado/texturas_laboratorio.py` |
| El laboratorio (una vista, o `todas`) | `blender -b --factory-startup -P presentación/armado/laboratorio_blender.py -- todas --calidad final` y después `python presentación/armado/laboratorio_revelado.py` |
| Qué señala cada rótulo de una vista | `blender -b --factory-startup -P presentación/armado/laboratorio_blender.py -- preparacion --rotulos` (no saca la imagen: dice qué objeto hay bajo cada punto) |
| Recorridos de la cámara entre vistas | `blender -b --factory-startup -P presentación/armado/laboratorio_blender.py -- recorrido` (los cuadros, unos 10 min por recorrido) y después `python presentación/armado/recorridos.py` (los videos) |
| Portada y cierre | `python presentación/armado/tapas.py` |
| El cuadro crudo de «Lo que ve la cámara» | `python presentación/armado/campo_crudo.py` |
| Clips de video | `python presentación/armado/clips.py` |
| Animación de la caminata al azar | `python presentación/armado/caminata_al_azar.py` |
| Clips del análisis de imagen | `python presentación/armado/pasos.py` (con `--prueba CARPETA` saca tres cuadros de cada uno en PNG, sin hacer los videos) |
| Tapas de los videos | `python presentación/armado/miniaturas.py` |
| Figuras (todas, o una sola pasando el nombre de su función) | `python presentación/armado/figuras_presentacion.py` |
| Ventanas de 9 µm | `python presentación/armado/ventanas.py` |
| Esquema de la trampa | `python presentación/armado/esquemas.py` |
| El pptx | `bun presentación/armado/armar.js` con `PPTXGENJS` apuntando a una instalación de pptxgenjs |

Los `.pptx` no están en el repositorio (pesan unos 37 MB cada uno por los videos embebidos; están en `.gitignore`): se arman con `armar.js` o se comparten por fuera.

`armar.js` pisa el pptx. Si ya lo editaste a mano, no lo corras encima: con la variable `SALIDA` escribe en otro archivo (`SALIDA="…/boceto v8.pptx" bun presentación/armado/armar.js`).

**Una diapositiva suelta:** `SOLO="¿Cómo ajustamos" SALIDA="…/diapositivas sueltas/máxima verosimilitud.pptx" bun presentación/armado/armar.js` arma un pptx con la única diapositiva que tiene eso en el título, sin secciones. `ROTULO="06   Caracterización de la trampa"` le cambia el rótulo de sección de arriba, por si en Drive la sección tiene otro número que acá. Van a `diapositivas sueltas/` (tampoco están en el repositorio).

Las vistas de la cámara están en `VISTAS`, arriba de `laboratorio_blender.py`. Los rótulos de las vistas `microscopio`, `preparacion` y `radiografia` están en `armado/rotulos_kit.json`, en pulgadas sobre la diapositiva, **tal como quedaron en Drive** (textos y lugares de la versión del 2/12). Mandan los rótulos: si se cambia la escena, lo señalado tiene que seguir bajo su punto, y `-- <vista> --rotulos` lo controla (por eso la gradilla de las muestras está donde está: `GRADILLA`, en `laboratorio_blender.py`).

**La mesa de preparación** (2/12): las muestras son microtubos de 1.5 ml, todos tapados, en una gradilla baja (antes eran tubos de ensayo, algunos destapados); para limpiar los vidrios hay un vaso con hisopos y una pinza de punta fina (nada apoyado sobre los vidrios limpios). Cambian las vistas `preparacion`, `kit_lejos` y `kit_encendido` (en las otras la mesa no se ve).

## La versión final: correcciones sobre el pptx de Drive

Desde el 2/12/2026 la presentación ya no se arma con `armar.js`: es el pptx que se edita en Drive
(`PINZAS ÓPTICAS - FINAL 2.pptx`, 29 diapositivas). `correcciones/corregir.py` lo corrige sin rehacerlo ni
cambiarle el orden y escribe `PINZAS ÓPTICAS - FINAL 2 corregida.pptx`, que es el que se pasa a HTML:

```
python presentación/correcciones/figuras_a_medida.py
python presentación/correcciones/corregir.py
python presentación/html/armar_html.py "presentación/PINZAS ÓPTICAS - FINAL 2 corregida.pptx"
```

Los dos últimos necesitan dos variables de entorno, porque usan bibliotecas que no están instaladas en el
repositorio ni en el entorno global: `PYLIB`, una carpeta con python-pptx (`pip install --target <carpeta> python-pptx`),
y `MODULOS`, una carpeta `node_modules` con MathJax (`bun add mathjax-full@3.2.2 @resvg/resvg-js`). Hace falta bun.

Qué hace `corregir.py` (el detalle, diapositiva por diapositiva, está en el script):

- **Alineación:** todos los cuadros de texto sin margen interno, para que el texto arranque en la grilla (0.75 in y
  6.92 in), igual que el título y las tarjetas; tarjetas de figura con el mismo trazo y 0.15 in de margen; las
  diapositivas 2, 11, 12, 13, 14, 15, 19, 22, 23, 24 y 27 reacomodadas; el mismo interlineado dentro de cada una.
- **Ecuaciones en LaTeX:** las ecuaciones sueltas se dibujan con `correcciones/mates.js` (MathJax, sin tener LaTeX
  instalado) y van como imagen, todas con el color de la tinta y apoyadas en la línea de base del texto de su
  renglón. Las fuentes están en `ECUACIONES`, arriba de `corregir.py`; los dibujos, en `correcciones/ecuaciones/`.
  Los símbolos dentro de un renglón (τ, κ, R_ap…) quedan en el pptx como texto en Cambria cursiva, para que el
  párrafo siga siendo texto; en la página HTML se dibujan con LaTeX (`html/mates_en_linea.json` dice cuál es cada uno).
- **Figuras a medida:** `correcciones/figuras_a_medida.py` rehace las figuras de datos de las diapositivas 12 a 15 y
  22 al tamaño exacto con que van y con la letra del cuerpo (Arial): son las mismas funciones de
  `armado/figuras_presentacion.py`. Salen a `correcciones/figuras/`. Las del barrido de potencias y de las patadas
  (diapositivas 18, 21, 23, 24 y 26) ya estaban a medida y en Arial: no se tocan.
- **Texto:** erratas, puntuación y coherencia mecánica (grandes / medianas / chicas, bines, x e y). De contenido,
  solo lo que el grupo decidió el 2 y el 3/12: en la 13, el radio aparente de cada tamaño y el ajuste lineal
  directo (MSD = 4Dτ), con los D de `todas_D_por_clase.csv` (muestra del 12/11) y sin los α; en la 14, los dos
  resultados en una frase y sin atribuir a la difracción la diferencia entre el radio aparente y el real; en la 23,
  la probabilidad del paso escrita como exponencial; en la 24, las dos frases debajo de las dos figuras (primero
  la de x e y); en las conclusiones, la fuerza máxima y que el centro se determina bien pero el radio cuesta más.
- **Apariciones por clic:** cada diapositiva con varios bloques los muestra de a uno. Son animaciones de PowerPoint
  («aparecer con un clic»), así que andan en el pptx, y `armar_html.py` las lee para la página.

Las formas se buscan por el número que les puso Drive («Google Shape;213;p18»): el script vale para **esta**
versión. Si se vuelve a editar en Drive, lo más simple es subir la corregida y seguir desde ahí.

## En PowerPoint y en PDF

`python presentación/correcciones/para_powerpoint.py` (con `PYLIB`, y PowerPoint y `pwsh` instalados) escribe
`PINZAS ÓPTICAS.pptx` y `PINZAS ÓPTICAS.pdf` a partir del pptx corregido, para llevar además de la página:

- **Imágenes de ahora:** las que se rehicieron después de subirlas a Drive (`html/imagenes_rehechas.json`).
- **Videos de verdad:** en Drive son una imagen fija; acá van adentro del archivo, arrancan solos cuando aparecen y
  se repiten. Los pone PowerPoint (`para_powerpoint.ps1`), que también agrega un fundido entre diapositivas.
- **La letra Play, incrustada.** La que incrusta Drive, PowerPoint no la lee: se saca y se le carga la de
  `html/fuentes/` solo mientras guarda (no queda instalada).
- **El PDF:** una página por diapositiva, completa, con los videos como su tapa.

No tiene lo que es propio de la página: la microesfera que guía, los recorridos de la cámara y el cierre dibujado.

## La versión HTML

Para presentar: las mismas diapositivas del pptx corregido, tal cual, con los videos andando y animaciones. `html/armar_html.py` convierte el pptx y arma una carpeta que se abre con doble clic, sin internet y sin instalar nada:

```
python "presentación/html/armar_html.py" "presentación/PINZAS ÓPTICAS - FINAL 2 corregida.pptx"
```

La carpeta queda en `C:\datos_pinzas\PINZAS ÓPTICAS - presentación\` (afuera del repositorio, porque lleva los videos): es la que se copia al pendrive. Adentro, `CÓMO USAR.txt` tiene las teclas.

**En internet:** la misma carpeta está publicada en <https://lennystratas.github.io/pinzas-opticas/> (GitHub Pages, repositorio público `lennystratas/pinzas-opticas`; no la indexan los buscadores). Después de rearmar la carpeta, `python presentación/html/publicar.py` la copia a `C:\datos_pinzas\pinzas-opticas-web\` (la copia de trabajo de ese repositorio) y la sube; tarda alrededor de un minuto en verse.

- **Cada vez que cambien las diapositivas en Drive:** bajar el pptx y volver a correr el comando. No hay nada que retocar a mano: cada forma del pptx (texto, imagen, tarjeta, línea) pasa a un elemento con la misma posición, letra y color.
- **Los videos:** Drive los deja como una imagen fija. El conversor reconoce esa imagen comparándola con las tapas de `recursos/portadas de video/` y pone en su lugar el video de `C:\datos_pinzas\PRESENTACION\`.
- **La animación** (`html/mundo.js`): una microesfera guía la presentación. Mientras está libre, la deriva la lleva de una diapositiva a la otra y va escribiendo los títulos; el resto del contenido se asienta en su lugar. En la diapositiva de sección «La pinza óptica» se prende el láser: la partícula viene a subrayar el título y queda atrapada ahí. Desde entonces está en un punto fijo, a la izquierda del título, y lo que se mueve es la diapositiva entera, de golpe, como la platina con una patada: la partícula apenas se aparta y vuelve. Las figuras llegan fuera de foco y se enfocan.
- **Bloques que aparecen con cada clic:** «siguiente» no siempre cambia de diapositiva: si a la que se ve le quedan bloques por aparecer, muestra el que sigue (sube apenas y se aclara; las figuras se enfocan; los videos arrancan). «Anterior» lo deshace, y al volver desde la diapositiva siguiente se la ve completa. Los bloques son las animaciones del pptx (cada grupo que aparece con un clic es un paso). Para cambiarlos: `animar(...)` en `correcciones/corregir.py`.
- **Matemática en el texto:** los símbolos dentro de un renglón se dibujan con MathJax al armar la página (quedan como dibujos dentro del html: no hace falta internet ni nada instalado para verla).
- **El cierre («Gracias»):** el fondo empieza vacío y los caminos se dibujan en vivo: son las trayectorias medidas de `LASER 5` (las mismas de la imagen de `tapas.py`, con el mismo encuadre), cada una dejada por su partícula, en unos 30 s. La guía es la atrapada: el láser la lleva hasta el lugar que tenía en esa grabación.
- **Con datos reales:** la microesfera de la animación se mueve con pasos medidos (los de las libres de `BROWNIANO 2`, sin la deriva, 8 veces más rápido), no con números al azar. Es la única: no hay otras partículas de fondo, que distraían. El láser es solo un punto rojo en su centro, como se ve en la cámara.
- **Recorridos de la cámara:** en la parte del laboratorio, al avanzar de una diapositiva a la siguiente se ve a la cámara yendo de una vista a la otra, en vez del fundido: del kit a la mesa de preparación, de ahí al microscopio, del microscopio a la computadora (al empezar «Del video a la trayectoria»; la mitad izquierda, que era fondo, se va aclarando) y, en «La pinza óptica», la cámara se acerca al equipo mientras las carcasas se vuelven transparentes hasta quedar en la radiografía del camino del láser (ahí la partícula ya está atrapada: el láser la lleva a su lugar durante el recorrido). Son videos de 2 a 2.5 s (`armado/recorridos.py`, con los cuadros de `laboratorio_blender.py -- recorrido`) que empiezan igual que el fondo de la diapositiva de la que salen y terminan igual que el de la que llegan. Están en `C:\datos_pinzas\PRESENTACION\recorrido_*.mp4`. Hacia atrás, la transición es la de siempre.
- **Imágenes rehechas:** `html/imagenes_rehechas.json` guarda la huella de cada imagen de Drive que se rehízo (las vistas del laboratorio, la figura del MSD con y sin deriva, la del MSD promedio, las dos del pozo con patadas) y qué archivo de `presentación/` va en su lugar. Si el pptx trae una de esas, el conversor pone la que hay ahora: así lo nuevo llega al HTML aunque en Drive siga lo anterior.
- **Lo que depende del contenido** está en `html/guion.js` y reconoce las diapositivas por el título, no por el número: en cuál se prende el láser, cuál es el cierre, entre cuáles hay un recorrido de la cámara, y lo propio de algunas (en la de la deriva la partícula se va; en la del barrido de potencia tiembla más en cada escalón). Si un título cambia, esa diapositiva se anima como las demás.
- `html/presentacion.js` es la navegación y las transiciones; `html/presentacion.css`, las capas; `html/fuentes/`, la letra Play (la que Drive les pone a los números grandes; licencia libre, `OFL.txt`).
