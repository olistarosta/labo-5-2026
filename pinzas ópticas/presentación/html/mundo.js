/* El mundo de la animación: la microesfera que guía la presentación (#guia, dibujada delante de las diapositivas).

   Se mueve con pasos medidos (pasos_medidos.js: pasos reales entre cuadros, sin la deriva). Mientras está libre, la
   deriva la lleva de una diapositiva a la otra y va escribiendo los títulos. Cuando se prende el láser queda atrapada
   en un punto fijo, con el punto rojo del láser en el centro, como se ve en la cámara: desde ahí lo que se mueve es
   todo lo demás, como cuando se le da una patada a la platina, y ella apenas se aparta y vuelve.

   En el cierre (#caminos, detrás del contenido) se dibujan en vivo las trayectorias medidas de una grabación
   (caminos.js): cada camino lo va dejando su partícula, y la guía es la atrapada, en el lugar del láser.

   Todo está en píxeles del escenario (1280 × 720). No sabe nada de las diapositivas: presentacion.js le dice qué hacer. */
window.Mundo = (() => {
  const ANCHO = 1280, ALTO = 720;
  const AZUL = "29,94,148", ROJO = "216,58,43";   // los colores de la presentación
  const PX_POR_UM = 6;          // escala del dibujo: una microesfera de 1.5 µm de radio mide 9 px
  const RAPIDEZ = 8;            // los pasos medidos se pasan 8 veces más rápido que en la realidad
  const RADIO = 8.5;            // radio de la guía [px]
  const TRAMPA_FIJA = { x: 37, y: 119.5 };   // dónde enfoca el láser normalmente: en el margen, a la altura del título
  const DUR_CIERRE = 30;        // cuánto tardan en dibujarse los caminos del cierre [s]
  const TAU_CASA = 2.2;         // libre y en reposo: cuánto tarda en volver cerca de donde quedó [s]
  const TAU_TRAMPA = 0.13;      // atrapada: tiempo de relajación del dibujo [s]
  const SIGMA_TRAMPA = 0.75;    // atrapada: cuánto tiembla a potencia máxima [px]
  const ARRASTRE = 0.02;        // fracción del corrimiento de la platina que arrastra a la partícula atrapada

  const medidos = (window.PASOS_MEDIDOS && window.PASOS_MEDIDOS.pasos.length) ? window.PASOS_MEDIDOS : null;
  const PASOS_POR_S = RAPIDEZ / (medidos ? medidos.dt : 0.1);
  // tamaño típico de un paso medido, por eje [µm]
  const PASO_TIPICO = medidos ? Math.sqrt(medidos.pasos.reduce((s, p) => s + p[0] * p[0] + p[1] * p[1], 0) / (2 * medidos.pasos.length)) : 0.123;

  /* Un caminante recorre la lista de pasos medidos desde un lugar propio. avanzar(dt) da lo que se movió [px]. */
  function caminante(desde) {
    let i = desde, f = 0;
    const paso = () => {
      if (medidos) return medidos.pasos[i % medidos.pasos.length];
      const g = () => (Math.random() + Math.random() + Math.random() + Math.random() - 2) * 0.87;   // sin datos: gaussiano
      return [0.123 * g(), 0.123 * g()];
    };
    return (dt) => {
      let falta = dt * PASOS_POR_S, dx = 0, dy = 0;
      while (falta > 0) {
        const p = paso(), tramo = Math.min(falta, 1 - f);
        dx += p[0] * tramo; dy += p[1] * tramo;
        f += tramo; falta -= tramo;
        if (f >= 1 - 1e-9) { f = 0; i += 1; }
      }
      return [dx * PX_POR_UM, dy * PX_POR_UM];
    };
  }

  const guia = { x: -60, y: 300, modo: "libre", casa: null, tiembla: [0, 0], d: [0, 0], camina: caminante(0), traza: [], visible: true };
  const estado = { laser: 0, laserHacia: 0, pulso: -1, potencia: 1, deriva: 1, vidaTraza: 3.2, potencias: null, relojPotencia: 0 };
  const DERIVA = [9.5, -3.2];   // la deriva [px/s]: hacia la derecha y un poco hacia arriba, como en la portada
  let lienzo, cg, lienzoCaminos, cc, k = 1, guion = null, anterior = 0, andando = false;
  let trampa = { x: TRAMPA_FIJA.x, y: TRAMPA_FIJA.y };   // dónde enfoca el láser ahora
  let mudanza = null;           // el láser llevando a la partícula de un lugar a otro durante una patada: {de, a}
  const cierre = { activo: false, t: 0, hechos: [], tinta: null, ct: null };
  let borraDesde = -1;          // lo dibujado antes de este instante se está borrando (dura BORRADO segundos)
  const BORRADO = 0.4;

  // ------------------------------------------------------------------------------------------- movimiento
  const facil = { entra: (t) => t * t * t, sale: (t) => 1 - Math.pow(1 - t, 3), ambas: (t) => (t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2) };

  function marcar(corte, vida) {                // agrega un punto al trazo (vida: cuánto dura ese punto, si no es lo normal)
    const t = performance.now() / 1000, u = guia.traza[guia.traza.length - 1];
    if (corte) { guia.traza.push({ corte: true, t }); return; }
    if (!u || u.corte || Math.hypot(u.x - guia.x, u.y - guia.y) > 0.35) guia.traza.push({ x: guia.x, y: guia.y, t, vida });
  }

  /* Un guion es una lista de tramos que la guía recorre en orden:
       {a: [x, y], dur, modo, alAvanzar, vida}   va en línea recta (con su temblor) hasta ahí
       {salto: [x, y]}                     aparece ahí (corta el trazo)
       {espera: s}      {hacer: fn}                                                    */
  function correr(tramos) {
    terminarGuion();
    return new Promise((listo) => { guion = { tramos, i: 0, t: 0, desde: null, listo }; });
  }
  function terminarGuion() {
    if (!guion) return;
    const g = guion; guion = null;
    for (let i = g.i; i < g.tramos.length; i++) {
      const s = g.tramos[i];
      if (s.salto) { guia.x = s.salto[0]; guia.y = s.salto[1]; marcar(true); }
      if (s.a) { guia.x = s.a[0]; guia.y = s.a[1]; if (s.alAvanzar) s.alAvanzar(guia.x, 1); marcar(true); }
      if (s.hacer) s.hacer();
    }
    guia.tiembla = [0, 0];
    g.listo();
  }
  function avanzarGuion(dt) {
    const g = guion;
    while (guion === g && g.i < g.tramos.length) {
      const s = g.tramos[g.i];
      if (s.hacer) { s.hacer(); g.i++; continue; }
      if (s.salto) { marcar(true); guia.x = s.salto[0]; guia.y = s.salto[1]; guia.tiembla = [0, 0]; g.i++; continue; }
      if (s.espera !== undefined) { g.t += dt; if (g.t < s.espera) { libre(dt); return; } g.t = 0; g.i++; dt = 0; continue; }
      if (!g.desde) g.desde = [guia.x - guia.tiembla[0], guia.y - guia.tiembla[1]];
      g.t += dt;
      const u = Math.min(1, g.t / s.dur), e = facil[s.modo || "ambas"](u);
      const paso = guia.camina(dt), afloja = Math.exp(-dt / 0.16);
      guia.tiembla = [(guia.tiembla[0] + paso[0] * 0.9) * afloja, (guia.tiembla[1] + paso[1] * 0.9) * afloja];
      const bx = g.desde[0] + (s.a[0] - g.desde[0]) * e, by = g.desde[1] + (s.a[1] - g.desde[1]) * e;
      guia.x = bx + guia.tiembla[0]; guia.y = by + guia.tiembla[1];
      if (s.alAvanzar) s.alAvanzar(bx, u);
      marcar(false, s.vida);
      if (u < 1) return;
      g.t = 0; g.desde = null; g.i++; dt = 0;
    }
    if (guion === g) { guion = null; g.listo(); }
  }

  function libre(dt) {
    const p = guia.camina(dt);
    guia.x += p[0]; guia.y += p[1];
    if (guia.casa) {
      const c = 1 - Math.exp(-dt / TAU_CASA);
      guia.x += (guia.casa.x - guia.x) * c; guia.y += (guia.casa.y - guia.y) * c;
    } else {                               // sin casa: se la lleva la deriva, y si sale del campo entra por el otro lado
      guia.x += DERIVA[0] * estado.deriva * dt; guia.y += DERIVA[1] * estado.deriva * dt;
      const m = 30;
      if (guia.x > ANCHO + m) { marcar(true); guia.x = -m; } else if (guia.x < -m) { marcar(true); guia.x = ANCHO + m; }
      if (guia.y > ALTO + m) { marcar(true); guia.y = -m; } else if (guia.y < -m) { marcar(true); guia.y = ALTO + m; }
    }
    marcar();
  }

  function atrapada(dt) {
    const p = guia.camina(dt), sigma = SIGMA_TRAMPA / Math.sqrt(estado.potencia);
    const c = sigma * Math.sqrt(2 / TAU_TRAMPA) / (PASO_TIPICO * PX_POR_UM * Math.sqrt(PASOS_POR_S)), afloja = Math.exp(-dt / TAU_TRAMPA);
    guia.d = [(guia.d[0] + p[0] * c) * afloja, (guia.d[1] + p[1] * c) * afloja];
    guia.x = trampa.x + guia.d[0]; guia.y = trampa.y + guia.d[1];
    marcar(!!mudanza);                         // mientras el láser la lleva de un lugar a otro no deja trazo
  }

  // ------------------------------------------------------------------------------------------- el cierre
  /* Los caminos medidos (window.CAMINOS: cada camino es [t, x, y, t, x, y, ...], en segundos de la grabación y píxeles
     del escenario) se van dibujando sobre una hoja aparte (cierre.tinta), más marcados hacia el final de cada uno. */
  function hojaNueva() {
    cierre.tinta = document.createElement("canvas");
    cierre.tinta.width = lienzoCaminos.width; cierre.tinta.height = lienzoCaminos.height;
    cierre.ct = cierre.tinta.getContext("2d");
    cierre.hechos = window.CAMINOS.caminos.map(() => 0);
  }
  function avanzarCierre(dt) {
    const C = window.CAMINOS;
    cierre.t = Math.min(C.dur, cierre.t + dt * C.dur / DUR_CIERRE);
    const ct = cierre.ct;
    ct.setTransform(k, 0, 0, k, 0, 0); ct.lineWidth = 1.35; ct.lineCap = "round";
    C.caminos.forEach((c, j) => {
      const n = c.length / 3;
      let i = cierre.hechos[j];
      while (i + 1 < n && c[3 * (i + 1)] <= cierre.t) {
        i += 1;
        const xa = c[3 * i - 2], ya = c[3 * i - 1], xb = c[3 * i + 1], yb = c[3 * i + 2];
        if (Math.abs(xb - xa) + Math.abs(yb - ya) < 40) {          // sin unir a través de un hueco del seguimiento
          ct.strokeStyle = "rgba(" + AZUL + "," + (0.1 + 0.8 * Math.pow(i / n, 1.6)).toFixed(3) + ")";
          ct.beginPath(); ct.moveTo(xa, ya); ct.lineTo(xb, yb); ct.stroke();
        }
      }
      cierre.hechos[j] = i;
    });
  }
  function dibujarCierre() {
    cc.setTransform(1, 0, 0, 1, 0, 0); cc.clearRect(0, 0, lienzoCaminos.width, lienzoCaminos.height);
    if (!cierre.activo) return;
    cc.drawImage(cierre.tinta, 0, 0);
    cc.setTransform(k, 0, 0, k, 0, 0);
    const C = window.CAMINOS;
    C.caminos.forEach((c, j) => {
      const n = c.length / 3, i = cierre.hechos[j];
      if (cierre.t < c[0]) return;
      let x = c[3 * i + 1], y = c[3 * i + 2];
      const andando = i + 1 < n;
      if (andando) {                                               // entre dos puntos medidos
        const u = (cierre.t - c[3 * i]) / (c[3 * (i + 1)] - c[3 * i]), xb = c[3 * (i + 1) + 1], yb = c[3 * (i + 1) + 2];
        if (Math.abs(xb - x) + Math.abs(yb - y) < 40) { x += (xb - x) * u; y += (yb - y) * u; }
      }
      if (!andando && !C.quedan[j]) return;                        // salió del cuadro: ya no se ve
      cc.beginPath(); cc.arc(x, y, 5.5, 0, 6.2832);                // la partícula que va dejando el camino
      cc.fillStyle = "rgba(246,244,240,0.9)"; cc.fill();
      cc.lineWidth = 1.5; cc.strokeStyle = "rgba(" + AZUL + ",0.85)"; cc.stroke();
    });
  }

  function avanzar(dt, ahora) {
    estado.laser += (estado.laserHacia - estado.laser) * (1 - Math.exp(-dt / 0.22));
    if (estado.pulso >= 0) { estado.pulso += dt; if (estado.pulso > 0.9) estado.pulso = -1; }
    if (estado.potencias && guia.modo === "atrapada") {          // el barrido de potencia: la trampa se afloja por escalones
      estado.relojPotencia += dt;
      const n = estado.potencias.length, escalon = Math.floor(estado.relojPotencia / 3.2) % n;
      estado.potencia += (estado.potencias[escalon] - estado.potencia) * (1 - Math.exp(-dt / 0.3));
    } else estado.potencia += (1 - estado.potencia) * (1 - Math.exp(-dt / 0.3));
    if (cierre.activo) avanzarCierre(dt);
    if (guion) avanzarGuion(dt);
    else if (guia.modo === "atrapada") atrapada(dt);
    else libre(dt);
    const vida = guia.modo === "atrapada" && !guion ? 0.9 : estado.vidaTraza;
    while (guia.traza.length && (ahora - guia.traza[0].t > (guia.traza[0].vida || vida) || (guia.traza[0].t < borraDesde && ahora - borraDesde > BORRADO))) guia.traza.shift();
  }

  // ------------------------------------------------------------------------------------------- dibujo
  function dibujar(ahora) {
    if (cc) dibujarCierre();
    cg.setTransform(k, 0, 0, k, 0, 0); cg.clearRect(0, 0, ANCHO, ALTO);
    const L = estado.laser * (0.45 + 0.55 * estado.potencia);
    const punto = () => {                    // el láser, como se ve en la cámara: un punto rojo (al prenderse, un instante más grande)
      if (L <= 0.01) return;
      const r = 4.2 * (1 + (estado.pulso >= 0 ? 1.3 * (1 - facil.sale(estado.pulso / 0.9)) : 0));
      const g = cg.createRadialGradient(trampa.x, trampa.y, 0, trampa.x, trampa.y, r);
      g.addColorStop(0, "rgba(" + ROJO + "," + L.toFixed(3) + ")"); g.addColorStop(0.45, "rgba(" + ROJO + "," + (0.95 * L).toFixed(3) + ")"); g.addColorStop(1, "rgba(" + ROJO + ",0)");
      cg.fillStyle = g; cg.beginPath(); cg.arc(trampa.x, trampa.y, r, 0, 6.2832); cg.fill();
    };
    if (!guia.visible) { punto(); return; }
    const vida = guia.modo === "atrapada" && !guion ? 0.9 : estado.vidaTraza, tr = guia.traza;
    cg.lineWidth = 1.35; cg.lineJoin = "round"; cg.lineCap = "round";
    for (let i = 1; i < tr.length; i++) {    // el trazo: más oscuro lo más reciente
      const a = tr[i - 1], b = tr[i];
      if (a.corte || b.corte) continue;
      let edad = 1 - (ahora - b.t) / (b.vida || vida);
      if (b.t < borraDesde) edad *= 1 - (ahora - borraDesde) / BORRADO;
      if (edad <= 0) continue;
      cg.strokeStyle = "rgba(" + AZUL + "," + (0.72 * edad * Math.sqrt(edad)).toFixed(3) + ")";
      cg.beginPath(); cg.moveTo(a.x, a.y); cg.lineTo(b.x, b.y); cg.stroke();
    }
    cg.beginPath(); cg.arc(guia.x, guia.y, RADIO, 0, 6.2832);
    cg.fillStyle = "rgba(246,244,240,0.86)"; cg.fill();
    cg.lineWidth = 2; cg.strokeStyle = "rgba(" + AZUL + ",0.95)"; cg.stroke();
    punto();
  }

  function cuadro(ms) {
    if (!andando) return;
    const ahora = ms / 1000, dt = Math.min(0.05, Math.max(0, ahora - anterior));
    anterior = ahora;
    avanzar(dt, ahora); dibujar(ahora);
    requestAnimationFrame(cuadro);
  }

  // ------------------------------------------------------------------------------------------- lo que se le pide
  return {
    get modo() { return guia.modo; },
    get donde() { return { x: guia.x, y: guia.y }; },      // dónde está la guía (para probar)
    iniciar(guiaEl, caminosEl) {
      lienzo = guiaEl; cg = guiaEl.getContext("2d");
      if (caminosEl && window.CAMINOS) { lienzoCaminos = caminosEl; cc = caminosEl.getContext("2d"); }
      andando = true; anterior = performance.now() / 1000; requestAnimationFrame(cuadro);
    },
    escalar(factor) {                         // factor = píxeles de pantalla por píxel del escenario
      k = Math.min(4, Math.max(0.5, factor));
      lienzo.width = Math.round(ANCHO * k); lienzo.height = Math.round(ALTO * k);
      if (cc) {
        lienzoCaminos.width = lienzo.width; lienzoCaminos.height = lienzo.height;
        if (cierre.activo) hojaNueva();        // al cambiar de tamaño se vuelve a dibujar lo ya recorrido
      }
    },
    /* Libre: la deriva se la lleva por la derecha, vuelve a entrar por la izquierda a la altura y (la del subrayado) y
       recorre el título de x0 a x1 (alAvanzar recibe por dónde va, para ir descubriéndolo). Queda en reposo al final
       del título, a media altura de la letra (yReposo). */
    escribir({ y, yReposo, x0, x1, dur, alEntrar, alAvanzar }) {
      guia.modo = "libre"; guia.casa = null; borraDesde = performance.now() / 1000;
      const tramos = [];
      if (guia.visible && guia.x > -20 && guia.x < ANCHO + 20) tramos.push({ a: [ANCHO + 50, guia.y - 14], dur: 0.14 + 0.2 * (ANCHO - guia.x) / ANCHO, modo: "entra", vida: 0.45 });
      tramos.push({ salto: [-40, y + 5] }, { hacer: () => { guia.visible = true; if (alEntrar) alEntrar(); } },
                  { a: [x0 - 16, y], dur: 0.12 + 0.08 * (x0 / 200), modo: "sale" },
                  { a: [x1, y], dur, modo: "ambas", alAvanzar },
                  { hacer: () => { guia.casa = { x: x1, y: yReposo === undefined ? y : yReposo }; } });
      return correr(tramos);
    },
    reposar(x, y) { terminarGuion(); guia.visible = true; guia.modo = "libre"; guia.casa = { x, y }; guia.x = x; guia.y = y; marcar(true); },
    /* La deriva se la lleva por la derecha y no vuelve hasta que se la llame (mientras se ve un recorrido de la cámara). */
    irse() {
      guia.modo = "libre"; guia.casa = null; borraDesde = performance.now() / 1000;
      if (!guia.visible) return Promise.resolve();
      return correr([{ a: [ANCHO + 50, guia.y - 14], dur: 0.14 + 0.2 * (ANCHO - guia.x) / ANCHO, modo: "entra", vida: 0.45 },
                     { hacer: () => { guia.visible = false; } }]);
    },
    /* Se prende el láser en (x, y), justo antes de donde empieza el título: la partícula entra por la izquierda a
       subrayarlo (a la altura yBajo) y, al pasar por el foco, queda atrapada ahí. */
    capturar({ x, y, yBajo, alEntrar }) {
      guia.modo = "libre"; guia.casa = null; borraDesde = performance.now() / 1000;
      const tramos = [];
      if (guia.visible && guia.x > -20 && guia.x < ANCHO + 20) tramos.push({ a: [ANCHO + 50, guia.y - 14], dur: 0.14 + 0.2 * (ANCHO - guia.x) / ANCHO, modo: "entra", vida: 0.45 });
      tramos.push({ salto: [-40, yBajo + 5] },
                  { hacer: () => { guia.visible = true; trampa = { x, y }; mudanza = null; estado.laserHacia = 1; estado.pulso = 0; if (alEntrar) alEntrar(); } },
                  { a: [x + 14, yBajo], dur: 0.2 + 0.1 * (x / 100), modo: "sale" },
                  { hacer: () => { guia.modo = "atrapada"; guia.d = [guia.x - trampa.x, guia.y - trampa.y]; } });
      return correr(tramos);
    },
    /* Atrapada sin ceremonia (al saltar a una diapositiva): en `donde` ([x, y]) o, si no se dice, en el lugar de siempre. */
    atraparYa(donde) {
      terminarGuion(); mudanza = null; guia.visible = true;
      trampa = donde ? { x: donde[0], y: donde[1] } : { x: TRAMPA_FIJA.x, y: TRAMPA_FIJA.y };
      estado.laserHacia = 1; estado.laser = 1; guia.modo = "atrapada"; guia.d = [0, 0]; guia.casa = null; guia.x = trampa.x; guia.y = trampa.y; marcar(true);
    },
    /* En la próxima patada el láser lleva a la partícula hasta `donde` ([x, y]; si no se dice, al lugar de siempre). */
    llevarTrampa(donde) {
      const a = donde ? { x: donde[0], y: donde[1] } : { x: TRAMPA_FIJA.x, y: TRAMPA_FIJA.y };
      mudanza = Math.hypot(a.x - trampa.x, a.y - trampa.y) > 0.5 ? { de: { x: trampa.x, y: trampa.y }, a } : null;
    },
    soltarYa() { terminarGuion(); mudanza = null; estado.laserHacia = 0; estado.laser = 0; guia.modo = "libre"; },
    /* El cierre: empezar a dibujar los caminos desde cero (true) o borrarlos (false). */
    cierre(si) {
      if (!cc) return;
      cierre.activo = !!si; cierre.t = 0;
      if (si) hojaNueva();
    },
    /* Una patada a la platina, de e0 a e1 de su recorrido (0 a 1): la diapositiva se corre un ancho entero y la atrapada
       apenas se aparta. La transición llama a esto en cada cuadro, con el mismo avance con que mueve las diapositivas. */
    patada(e0, e1, sentido) {
      if (mudanza) {
        trampa = { x: mudanza.de.x + (mudanza.a.x - mudanza.de.x) * e1, y: mudanza.de.y + (mudanza.a.y - mudanza.de.y) * e1 };
        if (e1 >= 1) mudanza = null;
      }
      if (guia.modo === "atrapada") guia.d[0] += -sentido * ANCHO * (e1 - e0) * ARRASTRE;
    },
    /* Lo propio de cada diapositiva (guion.js): deriva más fuerte, trazo más largo, barrido de potencia. */
    ajustar({ deriva = 1, traza = 3.2, potencias = null } = {}) {
      estado.deriva = deriva; estado.vidaTraza = traza; estado.potencias = potencias; estado.relojPotencia = 0;
    },
    soltarCasa() { if (guia.modo === "libre") guia.casa = null; },
    terminarGuion,
  };
})();
