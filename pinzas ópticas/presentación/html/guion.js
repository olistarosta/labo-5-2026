/* El guion de la animación: lo único que depende de qué dice cada diapositiva.
   Las diapositivas se reconocen por su título (no por su número), así que se pueden reordenar, agregar o sacar en el
   pptx sin tocar esto. Si un título cambia y ya no coincide, esa diapositiva simplemente se anima como las demás. */
window.GUION = {
  // La diapositiva de sección donde se prende el láser. Hasta ahí la partícula está libre; ahí, cuando viene a
  // subrayar el título, queda atrapada, y desde entonces lo que se mueve es todo lo demás.
  prende: /pinza óptica/i,

  // El cierre: el fondo empieza vacío y los caminos los van dibujando las partículas (las trayectorias medidas de
  // caminos.js), con la guía atrapada en el lugar del láser de esa grabación.
  cierre: /gracias/i,

  // Recorridos de la cámara por el laboratorio (armado/recorridos.py): al avanzar de la diapositiva «de» a la «a»,
  // que tienen que estar seguidas, se ve ese video. Hacia atrás, o si el video falta, la transición es la de siempre.
  recorridos: [
    { de: /^(desarrollo experimental|¿cómo grabamos las partículas\?)$/i, a: /preparación de la muestra/i, video: "recorrido_kit_a_preparacion" },
    { de: /preparación de la muestra/i, a: /^el microscopio$/i, video: "recorrido_preparacion_a_microscopio" },
    { de: /^el microscopio$/i, a: /del video a la trayectoria/i, video: "recorrido_microscopio_a_computadora" },
    { de: /lo que ve la cámara/i, a: /del video a la trayectoria/i, video: "recorrido_kit_a_computadora" },
    { de: /^la pinza óptica$/i, a: /camino del láser/i, video: "recorrido_kit_a_radiografia" },      // las carcasas se vuelven transparentes
  ],

  // Lo propio de algunas diapositivas (los números son factores sobre lo normal, salvo donde dice otra cosa).
  especiales: [
    { titulo: /caminatas? al azar|qué esperamos ver/i, traza: 14 },       // el trazo dura 14 s: se ve la caminata
    { titulo: /deriva/i, deriva: 3.5, traza: 18, sinCasa: true },         // la deriva se lleva a la partícula, con un trazo largo
    { titulo: /bajar la potencia|distintas potencias/i, potencias: [1, 0.48, 0.32] },   // 4.85, 2.31 y 1.56 mW: cada escalón tiembla más
  ],
};
