# Handoff: revisar en los videos las vueltas lentas de las patadas

Para un agente que trabaja en la computadora que tiene los videos (`C:\datos_pinzas\`) y la carpeta `TouchDesigner/` (que no va a git). Escrito el 30/11/2026.

## Qué se busca

En las patadas, cuando la partícula queda lejos del centro (3 a 6 µm), vuelve despacio: 1.5 a 5 s (15 a 60 cuadros). Esas vueltas son **las únicas mediciones de la cola del pozo** (fuerza débil, $F/\gamma$ de 1 a 3 µm/s), y la cola resultó no gaussiana. Algunas vueltas se ven en el video pero no están en los datos, o están con huecos, porque la detección no encuentra a la partícula en esos cuadros.

El objetivo es: **para cada patada de la lista, decir qué pasó en el video y, donde se pueda, recuperar las posiciones que faltan**, sin tocar todavía los ajustes.

## Estado actual (lo que ya está hecho)

Todo está en `main`. Leé primero:

- `pinzas ópticas/2 - potencial con patadas/RESUMEN.md`: qué se mide y los resultados.
- `pinzas ópticas/CUADERNO DE ANÁLISIS.md`, entradas del 30/11: qué se cambió hoy y por qué.
- `pinzas ópticas/codigo/pinzas_fuerza.py`: `seguir()`, `intervalos()` y `resumen_patadas()`.

La cadena de datos de las patadas:

1. `codigo/trampa_roi.py "<grabación>"` lee los TIFF de `C:\datos_pinzas\GRABACIONES\<grabación>\`, toma una ventana de ±128 px alrededor del láser y escribe `datos/<grabación>/trampa_detecciones.csv` (`cuadro, x_px, y_px, z`; `z` es el contraste de la detección, **no** la altura). Usa los bloques de `TouchDesigner/bloques/`, por eso solo corre en esa computadora. Umbral de detección: `UMBRAL = 8`.
2. `seguir()` arma la trayectoria de la partícula atrapada cuadro a cuadro (`seguida.csv`). Estados: `anclada` (en el centro, con mancha roja del láser), `seguida` (hacia adelante desde la anterior), `seguida_atras` (hacia atrás desde que se vuelve a anclar; nuevo de hoy), vacío (no hay).
3. `intervalos()` arma un intervalo por par de cuadros alrededor de cada patada (`fuerza_intervalos.csv`). La ventana termina 15 cuadros después de la patada, o más (hasta 60) si la partícula tarda en volver a anclarse y se la siguió sin cortes de más de 2 cuadros.
4. `resumen_patadas()` clasifica cada patada (`no se aparto`, `se aparto y volvio`, `escapo`).
5. Los notebooks `platina y patadas.ipynb` (escribe las tablas) y `fuerza y pozo.ipynb` (mapa de fuerza, pozo, ajustes) usan todo eso.

Hoy, el seguimiento hacia atrás y la ventana larga recuperaron unos 80 intervalos en la cola, y mostraron que `BARRIDO 1` n = 1, 7 y 14 no eran escapes sino vueltas de 3 a 5 s. Quedan los casos de abajo, que **solo se pueden resolver mirando el video**.

Grabaciones que entran al análisis del pozo: `BARRIDO 1` (100 ms por cuadro), `BARRIDO STEPSIZE 2` y `BARRIDO STEPSIZE 3` (80 ms). `BARRIDO 2`, `BARRIDO STEPSIZE` y `MUEVO A MANO` no entran a los ajustes; son de menor prioridad.

`cuadro` es el índice del cuadro desde 0 en la grabación, el mismo en `seguida.csv`, `trampa_detecciones.csv` y `patadas.csv`. El tiempo de cada cuadro está en `datos/<grabación>/seguida.csv` (`t_s`). Verificá con un par de cuadros que el índice coincide con el orden de las páginas de los TIFF antes de confiar en él.

## Las patadas para mirar, por prioridad

Los cuadros de la patada son los de la platina en movimiento (`cuadro_ini`–`cuadro_fin` en `resultados/patadas.csv`). Mirá desde 5 cuadros antes hasta que la partícula vuelve al centro (o 60 cuadros después).

### 1. Vueltas que se ven pero no están en los datos

| Grabación | n | Cuadros de la patada | Qué falta |
|---|---|---|---|
| `BARRIDO 1` | 12 | 2797–2799 | Del cuadro 2799 al 2813 **no hay ninguna detección** en la ventana; la partícula reaparece a 2 µm en el 2814 y se ancla en el 2815. En el 2798 estaba a 3.1 µm. |
| `BARRIDO STEPSIZE 3` | 33 | 3483–3487 | Se recuperó hacia atrás de 5.3 µm al centro, pero faltan los cuadros 3486–3487 (durante la patada, rápida) y el 3500 (a ~3 µm). |
| `BARRIDO 2` | 10 | 898–900 | 15 cuadros sin detección en la vuelta (desde 2.5 µm). Prioridad menor: partículas chicas. |

Para cada una: ¿dónde está la partícula en esos cuadros?, ¿por qué no se detecta? Hipótesis, en el orden en que las revisaría:
- **Desenfocada** (cambió de altura): se ve como un anillo más grande o más tenue. Esto importa más allá de recuperar la posición: si la partícula cambia de altura durante la patada, cambia el arrastre $\gamma$ (corrección de Faxén) y eso podría explicar la diferencia ida/vuelta de ~2σ que se vio en `BARRIDO STEPSIZE 2`.
- **Contraste bajo el umbral**: probá bajar `UMBRAL` solo para esos cuadros.
- **Fuera de la ventana** de ±128 px (≈ ±12 µm): improbable a 3 µm, pero verificalo.
- **Tapada** por otra partícula o por el halo del láser.

### 2. Conflicto con el cuaderno de laboratorio

| Grabación | n | Cuadros | Qué hay que decidir |
|---|---|---|---|
| `BARRIDO 1` | 7 | 2092–2094 | El cuaderno anota **escape**. El seguimiento ve una trayectoria continua que se queda a ~5.3 µm unos 2 s y vuelve al centro a los 3.6 s. ¿Es la misma partícula o otra que entra a la trampa? Si es la misma, se la dio por escapada porque tardó. |

### 3. Vueltas lentas recuperadas hoy: confirmar que es la misma partícula

El seguimiento las une sin cortes, pero conviene confirmarlo en el video (que no se haya pasado a una partícula vecina):

| Grabación | n | Cuadros de la patada | Vuelve desde | Tarda |
|---|---|---|---|---|
| `BARRIDO 1` | 1 | 627–630 | 6.3 µm | 4.7 s |
| `BARRIDO 1` | 7 | 2092–2094 | 5.6 µm | 3.6 s |
| `BARRIDO 1` | 14 | 2971–2973 | 5.9 µm | 2.9 s |
| `BARRIDO STEPSIZE 2` | 4 | 814–817 | 5.6 µm | 1.7 s |
| `BARRIDO STEPSIZE 3` | 33 | 3483–3487 | 5.3 µm | 1.4 s |
| `BARRIDO STEPSIZE` | 1 | 173–175 | 6.0 µm | 4.8 s |

### 4. Escapes: ¿escaparon de verdad?

Estas figuran como escapes y tienen muchos cuadros sin detección después de la patada; alguna puede ser una vuelta lenta que no se detectó:

| Grabación | n | Cuadros | Cuadros sin detección después |
|---|---|---|---|
| `BARRIDO 1` | 3 | 1162–1165 | 25 |
| `BARRIDO STEPSIZE 3` | 29 | 3089–3093 | 35 |
| `BARRIDO STEPSIZE 3` | 45 | 4464–4469 | 13 |
| `BARRIDO STEPSIZE 3` | 24, 53 | 2560–2564, 5013–5018 | 60 (toda la ventana) |

Y dos escapes con patadas chicas que el pozo no explica: `BARRIDO STEPSIZE` n = 8 (cuadros 851–852, 3.1 µm) y n = 15 (1566–1568, 1.7 µm). ¿Choca otra partícula?, ¿es una partícula distinta?, ¿error de seguimiento?

## Cómo trabajar

1. **Mirar.** `python codigo/ver_video.py "C:\datos_pinzas\GRABACIONES\<grabación>"` arma un MP4 para mirar (comprimido: solo para mirar). Para cada patada conviene armar **recortes** de la ventana de la trampa leyendo los TIFF directamente (como hace `trampa_roi.py`), cuadro a cuadro, con las detecciones de `trampa_detecciones.csv` y la posición de `seguida.csv` marcadas encima. Las figuras de recortes de `3 - potencial con barrido de potencias/figuras/ocho barridos/recortes_barrido_*.svg` son un ejemplo de lo que ya se hizo.
2. **Recuperar posiciones.** No sobrescribas `trampa_detecciones.csv`. Escribí las posiciones nuevas en `datos/<grabación>/trampa_detecciones_vueltas.csv`, con las mismas columnas más `origen` (`umbral_bajo`, `ventana_grande`, `manual`, ...). Preferí un método reproducible (por ejemplo, `trampa_roi.py` con umbral más bajo solo en esos cuadros) antes que marcar a mano; si marcás a mano, decilo en `origen`.
3. **Integrar** (solo si las posiciones nuevas son confiables): que `seguir()` pueda leer las detecciones extra además de las de siempre (por ejemplo, un parámetro `extra='trampa_detecciones_vueltas.csv'` que se concatena si existe). Después correr `platina y patadas.ipynb` y `fuerza y pozo.ipynb` (`jupyter nbconvert --to notebook --execute --inplace`).
4. **Comparar** con los valores de hoy (ajuste conjunto de las patadas horizontales de `BARRIDO 1` y `BARRIDO STEPSIZE 2`): $k$ = 36.0 ± 4.2 s⁻¹, $w$ = 1.18 ± 0.07 µm, $u_{max}$ = 25.7 ± 1.9 µm/s, $k w^2$ = 50 ± 5 µm²/s. Por serie: `BARRIDO 1` 33.9 / 1.27, `BARRIDO STEPSIZE 2` 41.3 / 0.98, `BARRIDO STEPSIZE 3` (y) 36.3 / 0.94. Profundidad en el centro con los tramos de ancho fijo con mínimo: −577, −548 y −447 $k_BT$. Si algo se mueve más que su error, explicá por qué.

## Qué entregar

- `2 - potencial con patadas/resultados/vueltas_revisadas.csv`: una fila por patada revisada, con `grabacion, n, que_se_ve` (texto corto), `misma_particula` (sí / no / no se sabe), `por_que_no_se_detectaba`, `cuadros_recuperados`, `resultado_corregido` (si cambia), `cambio_de_foco` (sí / no / no se sabe).
- Las figuras de recortes en `2 - potencial con patadas/figuras/vueltas/`.
- Una entrada nueva al final de `pinzas ópticas/CUADERNO DE ANÁLISIS.md` con lo que se encontró, y la respuesta en `2 - potencial con patadas/DUDAS.md` a las preguntas de este documento (`BARRIDO 1` n = 7 y n = 12, los dos escapes chicos).
- Si cambian los resultados: actualizar la conclusión de `fuerza y pozo.ipynb`, `RESUMEN.md`, `DUDAS.md` y la tabla del `README.md` del proyecto, como se hizo hoy.

## Reglas del repositorio

- Punto decimal en todo (`0.83`, no `0,83`), también en figuras y LaTeX (ver `AGENTS.md`).
- Los gráficos de datos siguen `ESTILO_FIGURAS.md` (en la raíz del repo). En esta carpeta las figuras se guardan en SVG (función `guardar` de los notebooks).
- Los videos y los TIFF no van al repo. El análisis se hace siempre sobre los TIFF; el MP4 es solo para mirar.
- Los parámetros del seguimiento están arriba de `codigo/pinzas_fuerza.py` (`SALTO_MAX_PX`, `ANCLA_PX`, `LEJOS_PX`, `ROJO_MIN`, `SALTO_ATRAS_PX`, `HUECO_MAX`, `DESPUES_MAX`). Si cambiás alguno, decí por qué y qué cambia en los resultados.
