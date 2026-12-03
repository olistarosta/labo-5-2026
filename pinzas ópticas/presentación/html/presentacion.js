/* La presentación: navegación y transiciones.

   Teclas:  → espacio Enter AvPág  siguiente      ← Retroceso RePág  anterior      Inicio / Fin
            F  pantalla completa      N  notas del orador      un número y Enter  ir a esa diapositiva
   Clic: siguiente (sobre un video: lo pausa o lo sigue).   Con «?estatico» en la dirección no hay animaciones.

   «Siguiente» no siempre cambia de diapositiva: si a la que se está viendo le quedan bloques por aparecer (los
   «pasos», que son las animaciones por clic del pptx: data-paso), muestra el que sigue. «Anterior» lo deshace. Al
   volver a una diapositiva desde la siguiente se la ve completa.

   Hay dos transiciones, según dónde esté la partícula guía (mundo.js):
   - libre: lo viejo se desvanece, la deriva se lleva a la partícula, que vuelve a entrar por la izquierda y escribe el
     título nuevo; el resto del contenido se asienta en su lugar.
   - atrapada (desde que se prende el láser): la diapositiva entera se corre de golpe, como la platina, y la partícula
     se queda en el foco.
   En las dos, las figuras (las imágenes que están sobre una tarjeta) llegan fuera de foco y se enfocan.
   En la diapositiva del cierre el fondo empieza vacío y los caminos se dibujan en vivo (mundo.js).
   Entre algunas diapositivas del laboratorio, al avanzar se ve un recorrido de la cámara de una vista a la otra (guion.js). */
(() => {
  const ANCHO = 1280, ALTO = 720;
  const ESTATICO = new URLSearchParams(location.search).has("estatico");
  const escenario = document.getElementById("escenario");
  const diapositivas = [...document.querySelectorAll("section.d")];
  const fondos = [...document.querySelectorAll(".fondo")];
  const GUION = window.GUION || { prende: /^$/, especiales: [] };
  const M = ESTATICO ? null : window.Mundo;

  const iPrende = diapositivas.findIndex((d) => d.dataset.diseno === "Sección" && GUION.prende.test(d.dataset.titulo));
  const llegaAtrapada = (i) => iPrende >= 0 && i > iPrende;
  // el cierre: la diapositiva donde los caminos se dibujan en vivo, con la atrapada en el lugar del láser de esa grabación
  const iCierre = M && GUION.cierre && window.CAMINOS ? diapositivas.findIndex((d, i) => llegaAtrapada(i) && GUION.cierre.test(d.dataset.titulo)) : -1;
  const trampaDe = (i) => (i === iCierre ? window.CAMINOS.laser : null);
  const lienzoCaminos = document.getElementById("caminos");
  if (iCierre >= 0) { fondos[iCierre].style.backgroundImage = "none"; fondos[iCierre].style.backgroundColor = "#e9e6e0"; }
  // los recorridos de la cámara: un video por cada par de diapositivas seguidas que lo tenga (se ve al avanzar de una a la otra)
  const recorridos = new Map();
  if (M) for (const r of GUION.recorridos || []) {
    const i = diapositivas.findIndex((d, k) => k + 1 < diapositivas.length && r.de.test(d.dataset.titulo) && r.a.test(diapositivas[k + 1].dataset.titulo));
    if (i < 0) continue;
    const v = document.createElement("video");
    v.className = "recorrido"; v.muted = true; v.playsInline = true; v.preload = "auto";
    v.src = "multimedia/videos/" + encodeURIComponent(r.video) + ".mp4";
    document.getElementById("fondos").appendChild(v);
    recorridos.set(i, v);
  }
  const especial = (i) => GUION.especiales.find((e) => e.titulo.test(diapositivas[i].dataset.titulo)) || {};

  let actual = -1, escala = 1, ocupada = null, turno = 0, esperas = [];

  // --------------------------------------------------------------------------------------------- pasos dentro de una diapositiva
  let paso = 0;                                // cuántos bloques de la diapositiva actual ya aparecieron
  const pasosDe = (i) => (ESTATICO ? 0 : Number(diapositivas[i].dataset.pasos) || 0);
  const delPaso = (i, k) => [...diapositivas[i].querySelectorAll('[data-paso="' + k + '"]')];
  function prepararPasos(i, mostrados) {       // deja a la vista los bloques hasta `mostrados` y en espera los demás
    for (const e of diapositivas[i].querySelectorAll("[data-paso]")) e.classList.toggle("espera", !ESTATICO && Number(e.dataset.paso) > mostrados);
    if (i === actual || actual < 0) paso = mostrados;
  }
  /* Aparece el bloque k: cada elemento sube apenas y se aclara; las figuras, además, se enfocan; los videos arrancan. */
  function revelar(k) {
    delPaso(actual, k).forEach((e, n) => {
      e.classList.remove("espera");
      const previa = e.style.transform || "", demora = Math.min(n, 6) * 35;
      e.animate([{ opacity: 0, transform: "translateY(7px) " + previa }, { opacity: 1, transform: previa || "none" }],
                { duration: 380, delay: demora, easing: "cubic-bezier(.16,1,.3,1)", fill: "backwards" });
      const im = e.matches(".f[data-figura]") ? e.querySelector("img") : null;
      if (im) im.animate([{ filter: "blur(9px)" }, { filter: "blur(0px)" }], { duration: 420, delay: demora, easing: "cubic-bezier(.2,.7,.2,1)", fill: "backwards" });
      for (const v of e.querySelectorAll("video")) { v.currentTime = 0; const p = v.play(); if (p) p.catch(() => {}); }
    });
    paso = k;
  }
  function esconder(k) {
    for (const e of delPaso(actual, k)) { e.classList.add("espera"); for (const v of e.querySelectorAll("video")) v.pause(); }
    paso = k - 1;
  }
  function avanzar() {
    if (actual >= 0 && paso < pasosDe(actual)) { terminar(); revelar(paso + 1); } else ir(actual + 1);
  }
  function retroceder() {
    if (actual >= 0 && paso > 0 && pasosDe(actual)) { terminar(); esconder(paso); } else ir(actual - 1, true);
  }

  /* Las figuras son las imágenes apoyadas sobre una tarjeta: llegan fuera de foco y se enfocan, como en el microscopio. */
  const num = (v) => parseFloat(v) || 0;
  for (const d of diapositivas) {
    const tarjetas = [...d.querySelectorAll('.f[data-rol="tarjeta"]')].map((t) => t.style);
    for (const im of d.querySelectorAll('.f[data-rol="imagen"]')) {
      const cx = num(im.style.left) + num(im.style.width) / 2, cy = num(im.style.top) + num(im.style.height) / 2;
      if (tarjetas.some((t) => cx > num(t.left) && cx < num(t.left) + num(t.width) && cy > num(t.top) && cy < num(t.top) + num(t.height))) im.dataset.figura = "1";
    }
  }
  for (const u of new Set(fondos.map((f) => f.style.backgroundImage).filter(Boolean))) {   // los fondos, cargados de antemano
    const m = /url\(["']?(.*?)["']?\)/.exec(u);
    if (m) { const im = new Image(); im.src = m[1]; (window.__fondos = window.__fondos || []).push(im); }
  }
  const FUERA_DE_FOCO = { opacity: 0.45, filter: "blur(8px)" };          // cómo viajan las figuras durante una patada
  function enfocarFiguras(seccion, demora, desde) {
    [...seccion.querySelectorAll('.f[data-figura] img')].forEach((im, k) => {
      im.animate([desde || { opacity: 0, filter: "blur(10px)" }, { opacity: 1, filter: "blur(0px)" }],
                 { duration: 340, delay: demora + 60 * k, easing: "cubic-bezier(.2,.7,.2,1)", fill: "backwards" });
    });
  }

  // --------------------------------------------------------------------------------------------- utilidades
  function ajustar() {
    escala = Math.min(innerWidth / ANCHO, innerHeight / ALTO);
    escenario.style.transform = "scale(" + escala + ")";
    if (M) M.escalar(escala * (devicePixelRatio || 1));
  }
  function caja(el) {                          // la caja de un elemento, en píxeles del escenario
    const r = el.getBoundingClientRect(), e = escenario.getBoundingClientRect();
    return { x: (r.left - e.left) / escala, y: (r.top - e.top) / escala, w: r.width / escala, h: r.height / escala };
  }
  function renglones(el) {                     // los renglones de texto de un elemento: [{x0, x1, medio, bajo}], de arriba a abajo
    const e = escenario.getBoundingClientRect(), filas = [], rango = document.createRange();
    const nodos = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    for (let t = nodos.nextNode(); t; t = nodos.nextNode()) {
      if (!t.nodeValue.trim()) continue;
      rango.selectNodeContents(t);
      for (const r of rango.getClientRects()) {
        if (r.width < 1) continue;
        const medio = (r.top + r.height * 0.56 - e.top) / escala, x0 = (r.left - e.left) / escala, x1 = (r.right - e.left) / escala;
        const f = filas.find((q) => Math.abs(q.medio - medio) < r.height / escala * 0.5);
        if (f) { f.x0 = Math.min(f.x0, x0); f.x1 = Math.max(f.x1, x1); } else filas.push({ x0, x1, medio, bajo: (r.top + r.height * 0.93 - e.top) / escala });
      }
    }
    return filas.sort((a, b) => a.medio - b.medio);
  }
  function despues(ms, f) { const mio = turno; esperas.push(setTimeout(() => { if (mio === turno) f(); }, ms)); }
  function videos(i, andar) {
    for (const v of diapositivas[i].querySelectorAll("video")) {
      if (andar && v.closest(".espera")) continue;          // los de un bloque que todavía no apareció arrancan con él
      if (andar) { v.currentTime = 0; const p = v.play(); if (p) p.catch(() => {}); } else v.pause();
    }
  }
  function ver(i, si) { diapositivas[i].classList.toggle("visible", si); fondos[i].classList.toggle("visible", si); }
  function mismoFondo(a, b) { return fondos[a].style.backgroundImage === fondos[b].style.backgroundImage && fondos[a].style.backgroundColor === fondos[b].style.backgroundColor; }

  /* Termina ya todo lo que esté en marcha (para que apretar dos veces seguidas no deje nada a medias). */
  function terminar() {
    turno += 1;
    esperas.forEach(clearTimeout); esperas = [];
    if (M) M.terminarGuion();
    if (ocupada) { const f = ocupada; ocupada = null; f(); }
    for (const a of document.getAnimations()) { try { a.finish(); } catch (e) { a.cancel(); } }
  }

  // --------------------------------------------------------------------------------------------- transición libre
  /* El contenido se asienta: cada elemento llega desde un lugar apenas corrido al azar y se queda en el suyo, primero lo
     de arriba a la izquierda. Lo que está sobre una tarjeta llega junto con ella. */
  function asentar(seccion, demora, conTitulo, dejar) {
    const els = [...seccion.querySelectorAll(".f")].filter((e) => (conTitulo || e.dataset.rol !== "titulo") && !(dejar && dejar(e)));
    const cajas = new Map(els.map((e) => [e, caja(e)]));
    const tarjetas = els.filter((e) => e.dataset.rol === "tarjeta" || e.dataset.rol === "etiqueta");
    const corrimientos = new Map();
    for (const e of els) {
      const c = cajas.get(e), cx = c.x + c.w / 2, cy = c.y + c.h / 2;
      let grupo = e;
      for (const t of tarjetas) {
        const q = cajas.get(t);
        if (t !== e && cx > q.x && cx < q.x + q.w && cy > q.y && cy < q.y + q.h && q.w * q.h > c.w * c.h) { grupo = t; break; }
      }
      if (!corrimientos.has(grupo)) {
        const q = cajas.get(grupo), a = Math.random() * 6.2832, largo = 7 + Math.random() * 9;
        corrimientos.set(grupo, { dx: Math.cos(a) * largo, dy: Math.sin(a) * largo, demora: demora + 420 * (0.35 * q.x / ANCHO + 0.65 * q.y / ALTO) });
      }
      const g = corrimientos.get(grupo), quieto = ["linea", "punto", "numero", "rotulo"].includes(e.dataset.rol);
      const previa = e.style.transform || "";
      e.animate([{ opacity: 0, transform: (quieto ? "" : "translate(" + g.dx.toFixed(1) + "px," + g.dy.toFixed(1) + "px) ") + previa }, { transform: previa || "none" }],
                { duration: quieto ? 420 : 640, delay: g.demora + (quieto ? 140 : 0), easing: "cubic-bezier(.16,1,.3,1)", fill: "backwards" });
    }
  }

  /* dejar(e): los elementos que ya están a la vista al llegar y no tienen que volver a entrar (lo que mostró un recorrido). */
  function entrarLibre(a, desde, dejar) {
    const seccion = diapositivas[a], titulo = seccion.querySelector('.f[data-rol="titulo"]');
    const escondidas = dejar ? [...seccion.querySelectorAll(".f")].filter((e) => !dejar(e)) : null;
    const esconder = (si) => {                 // hasta que la partícula entra, de la diapositiva nueva solo se ve el fondo (y lo que se deja)
      if (escondidas) escondidas.forEach((e) => e.classList.toggle("oculta", si)); else seccion.style.visibility = si ? "hidden" : "";
    };
    ver(a, true);
    fondos[a].style.zIndex = 2;
    const cambiaFondo = desde >= 0 && !mismoFondo(a, desde);
    if (cambiaFondo) fondos[a].animate([{ opacity: 0 }, { opacity: 1 }], { duration: 520, easing: "ease-out" });
    if (desde >= 0) {
      const vieja = diapositivas[desde];
      videos(desde, false);
      vieja.animate([{ opacity: 1, transform: "none" }, { opacity: 0, transform: "translateX(18px)" }], { duration: 210, easing: "ease-in" })
        .finished.then(() => { vieja.classList.remove("visible"); }, () => {});
    }
    const filas = titulo ? renglones(titulo) : [];
    let entro = false;
    const limpiar = () => {
      if (titulo) { titulo.classList.remove("escribiendo"); titulo.style.removeProperty("--p"); }
      esconder(false);
      if (desde >= 0 && desde !== a) { ver(desde, false); }
      fondos[a].style.zIndex = "";
      videos(a, true);
    };
    ocupada = limpiar;
    if (!filas.length) { asentar(seccion, 120, false, dejar); M.reposar(40, 120); despues(900, () => { ocupada = null; limpiar(); alLlegar(a); }); return; }
    const c = caja(titulo), ultima = filas[filas.length - 1];
    const x0 = Math.min(...filas.map((f) => f.x0)), x1 = Math.max(...filas.map((f) => f.x1)) + 30;
    esconder(true);
    const mio = turno;
    // por si el navegador no está dibujando (ventana en segundo plano): que el contenido no quede escondido
    despues(1500, () => { if (!entro) M.terminarGuion(); });
    const alEntrar = (conTitulo) => {
      entro = true;
      esconder(false);
      if (!conTitulo) { titulo.classList.add("escribiendo"); titulo.style.setProperty("--p", "0"); }
      asentar(seccion, conTitulo ? 40 : 90, conTitulo, dejar);
      enfocarFiguras(seccion, 300);
      videos(a, true);
    };
    if (a === iPrende) {                       // se prende el láser: la partícula viene a subrayar el título y queda atrapada
      M.capturar({ x: ultima.x0 - 19, y: ultima.medio, yBajo: ultima.bajo, alEntrar: () => alEntrar(true) }).then(() => {
        if (mio !== turno) return;
        despues(500, () => { ocupada = null; limpiar(); alLlegar(a); });
      });
      return;
    }
    M.escribir({
      y: ultima.bajo, yReposo: ultima.medio, x0, x1, dur: 0.45 + 0.6 * Math.min(1, (x1 - x0) / 1000),
      alEntrar: () => alEntrar(false),
      alAvanzar: (x) => titulo.style.setProperty("--p", Math.max(0, Math.min(1.08, (x - c.x + 14) / c.w)).toFixed(4)),
    }).then(() => {
      if (mio !== turno) return;
      despues(350, () => { ocupada = null; limpiar(); alLlegar(a); });
    });
  }

  // --------------------------------------------------------------------------------------------- recorrido de la cámara
  /* Entre dos diapositivas con un recorrido (guion.js): lo viejo se desvanece, se ve el video de la cámara yendo de una
     vista a la otra (empieza como el fondo de la que se va y termina como el de la que llega) y después entra el contenido. */
  function entrarConRecorrido(a, desde, v) {
    const vieja = diapositivas[desde];
    videos(desde, false);
    vieja.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 220, easing: "ease-in" }).finished.then(() => { vieja.classList.remove("visible"); }, () => {});
    M.irse();
    let llego = false;
    const quitar = () => { v.onended = null; v.pause(); v.style.display = "none"; };
    ocupada = () => { llego = true; quitar(); ver(desde, false); ver(a, true); videos(a, true); };
    const llegar = () => {
      if (llego) return;
      llego = true;
      ver(a, true); ver(desde, false);
      v.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 160 }).finished.then(quitar, quitar);
      ocupada = null;
      // lo grande que el video ya mostró en su lugar (la foto del microscopio) no vuelve a entrar
      entrarLibre(a, -1, (e) => e.dataset.rol === "imagen" && num(e.style.width) * num(e.style.height) > 0.3 * ANCHO * ALTO);
    };
    v.currentTime = 0; v.style.display = "block";
    v.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 140 });
    v.onended = llegar;
    const p = v.play();
    if (p) p.catch(llegar);
    despues(((v.duration || 2) + 0.6) * 1000, llegar);
  }

  /* Lo mismo con la partícula ya atrapada (de «La pinza óptica» al camino del láser): mientras la cámara se acerca al
     equipo, el láser lleva a la partícula a su lugar de siempre, y al llegar el contenido se asienta. */
  function entrarConRecorridoAtrapada(a, desde, v) {
    const vieja = diapositivas[desde], mio = turno;
    videos(desde, false);
    vieja.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 220, easing: "ease-in" }).finished.then(() => { vieja.classList.remove("visible"); }, () => {});
    let llego = false, hecho = 0;
    const quitar = () => { v.onended = null; v.pause(); v.style.display = "none"; };
    const llevar = (e) => { M.patada(hecho, e, 0); hecho = e; };          // sin corrimiento: solo se muda el láser
    ocupada = () => { llego = true; quitar(); llevar(1); ver(desde, false); ver(a, true); videos(a, true); };
    const llegar = () => {
      if (llego) return;
      llego = true;
      llevar(1);
      ver(a, true); ver(desde, false);
      v.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 160 }).finished.then(quitar, quitar);
      ocupada = null;
      asentar(diapositivas[a], 40, true);
      enfocarFiguras(diapositivas[a], 300);
      videos(a, true);
      alLlegar(a);
    };
    const seguir = () => {                     // la partícula llega a su lugar en la primera mitad del recorrido
      if (mio !== turno || llego) return;
      const u = Math.min(1, v.currentTime / (0.5 * (v.duration || 2.5)));
      llevar(u * u * (3 - 2 * u));
      requestAnimationFrame(seguir);
    };
    v.currentTime = 0; v.style.display = "block";
    v.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 140 });
    v.onended = llegar;
    const p = v.play();
    if (p) p.catch(llegar);
    requestAnimationFrame(seguir);
    despues(((v.duration || 2.5) + 0.6) * 1000, llegar);
  }

  // --------------------------------------------------------------------------------------------- patada
  function entrarConPatada(a, desde, sentido) {
    const nueva = [diapositivas[a], fondos[a]], vieja = [diapositivas[desde], fondos[desde]];
    if (desde === iCierre) vieja.push(lienzoCaminos);        // los caminos del cierre se van con su diapositiva
    ver(a, true); videos(desde, false); videos(a, true);
    const dur = 560, t0 = performance.now(), mio = turno;
    let hecho = 0;
    const poner = (e) => {
      for (const n of nueva) n.style.transform = "translateX(" + (sentido * ANCHO * (1 - e)).toFixed(2) + "px)";
      for (const v of vieja) v.style.transform = "translateX(" + (-sentido * ANCHO * e).toFixed(2) + "px)";
      M.patada(hecho, e, sentido); hecho = e;
    };
    const figuras = [...diapositivas[a].querySelectorAll('.f[data-figura] img')];
    for (const im of figuras) { im.style.opacity = FUERA_DE_FOCO.opacity; im.style.filter = FUERA_DE_FOCO.filter; }
    const limpiar = () => {
      poner(1);
      if (desde === iCierre) M.cierre(false);
      for (const n of nueva.concat(vieja)) n.style.transform = "";
      for (const im of figuras) { im.style.opacity = ""; im.style.filter = ""; }
      ver(desde, false);
    };
    ocupada = limpiar;
    poner(0);
    const cuadro = (ms) => {
      if (mio !== turno) return;
      const u = Math.min(1, (ms - t0) / dur), e = u < 0.5 ? 16 * u * u * u * u * u : 1 - Math.pow(-2 * u + 2, 5) / 2;
      poner(e);
      if (u < 1) requestAnimationFrame(cuadro); else { ocupada = null; limpiar(); enfocarFiguras(diapositivas[a], 0, FUERA_DE_FOCO); alLlegar(a); }
    };
    requestAnimationFrame(cuadro);
  }

  /* Lo que pasa una vez que la diapositiva llegó: lo propio de esa diapositiva y, en el cierre, empezar a dibujar los caminos. */
  function alLlegar(i) {
    const e = especial(i);
    M.ajustar(e);
    if (e.sinCasa) M.soltarCasa();
    if (i === iCierre) M.cierre(true);
  }

  // --------------------------------------------------------------------------------------------- ir a una diapositiva
  /* completa: llegar con todos los bloques ya a la vista (al volver para atrás). */
  function ir(n, completa) {
    n = Math.max(0, Math.min(diapositivas.length - 1, n));
    if (n === actual) return;
    const desde = actual;
    actual = -1;                               // (para que prepararPasos fije el paso de la que llega)
    prepararPasos(n, completa ? pasosDe(n) : 0);
    actual = desde;
    if (ESTATICO) {
      if (desde >= 0) ver(desde, false);
      ver(n, true);
    } else {
      terminar();
      M.ajustar({});
      if (llegaAtrapada(n)) {
        if (M.modo !== "atrapada") M.atraparYa(desde < 0 ? trampaDe(n) : trampaDe(desde));
        M.llevarTrampa(trampaDe(n));            // si el láser está en otro lugar, lleva a la partícula durante la patada
        const v = n === desde + 1 ? recorridos.get(desde) : null;        // un recorrido de la cámara en lugar de la patada
        if (desde < 0) { ver(n, true); videos(n, true); alLlegar(n); }
        else if (v && v.readyState >= 2 && !v.error) entrarConRecorridoAtrapada(n, desde, v);
        else entrarConPatada(n, desde, n > desde ? 1 : -1);
      } else {
        if (M.modo === "atrapada") M.soltarYa();
        if (desde === iCierre) M.cierre(false);
        const v = n === desde + 1 ? recorridos.get(desde) : null;        // solo hacia adelante, y si el video cargó
        if (v && v.readyState >= 2 && !v.error) entrarConRecorrido(n, desde, v); else entrarLibre(n, desde);
      }
    }
    actual = n;
    history.replaceState(null, "", location.pathname + location.search + "#" + (n + 1));
    const notas = document.getElementById("notas");
    if (!notas.hidden) notas.textContent = diapositivas[n].querySelector(".notas").textContent || "(sin notas)";
  }

  // --------------------------------------------------------------------------------------------- teclado y ratón
  let cifras = "", cartel = null, quieto = null;
  function mostrarCifras() {
    if (!cartel) { cartel = document.createElement("div"); cartel.id = "ir"; document.body.appendChild(cartel); }
    cartel.hidden = !cifras; cartel.textContent = "ir a " + cifras;
  }
  addEventListener("keydown", (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (/^[0-9]$/.test(e.key)) { cifras = (cifras + e.key).slice(-3); mostrarCifras(); return; }
    if (e.key === "Enter" && cifras) { ir(parseInt(cifras, 10) - 1); cifras = ""; mostrarCifras(); return; }
    if (e.key === "Escape" && cifras) { cifras = ""; mostrarCifras(); return; }
    if (["ArrowRight", "ArrowDown", "PageDown", " ", "Enter"].includes(e.key)) { e.preventDefault(); avanzar(); }
    else if (["ArrowLeft", "ArrowUp", "PageUp", "Backspace"].includes(e.key)) { e.preventDefault(); retroceder(); }
    else if (e.key === "Home") ir(0);
    else if (e.key === "End") ir(diapositivas.length - 1);
    else if (e.key === "f" || e.key === "F") { if (document.fullscreenElement) document.exitFullscreen(); else document.documentElement.requestFullscreen().catch(() => {}); }
    else if (e.key === "n" || e.key === "N") {
      const notas = document.getElementById("notas");
      notas.hidden = !notas.hidden;
      notas.textContent = diapositivas[actual].querySelector(".notas").textContent || "(sin notas)";
    }
  });
  escenario.addEventListener("click", (e) => {
    const v = e.target.closest("video");
    if (v) { if (v.paused) v.play(); else v.pause(); return; }
    avanzar();
  });
  addEventListener("contextmenu", (e) => { e.preventDefault(); retroceder(); });
  addEventListener("mousemove", () => {
    document.body.classList.remove("sin-cursor"); clearTimeout(quieto);
    quieto = setTimeout(() => document.body.classList.add("sin-cursor"), 2500);
  });
  addEventListener("resize", ajustar);
  addEventListener("hashchange", () => ir((parseInt(location.hash.slice(1), 10) || 1) - 1));

  if (M) M.iniciar(document.getElementById("guia"), lienzoCaminos);
  else for (const l of document.querySelectorAll("canvas")) l.style.display = "none";
  ajustar();
  const arranque = () => ir((parseInt(location.hash.slice(1), 10) || 1) - 1);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(arranque); else arranque();
})();
