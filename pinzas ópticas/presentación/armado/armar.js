// Arma «PINZAS ÓPTICAS - boceto.pptx» con pptxgenjs.
//
// Uso (desde cualquier lado; pptxgenjs no está instalado en el repo):
//   PPTXGENJS=<carpeta>/node_modules/pptxgenjs  bun presentación/armado/armar.js
//   (opcional) APLICAR_TEMA=<ruta a apply_theme.js> para que los colores queden en el tema del pptx
//
// Lee todo de presentación/recursos/ (laboratorio, figuras, ventanas, esquemas, portadas de video)
// y los clips de C:/datos_pinzas/PRESENTACION/. Cada recurso lo genera un script de esta carpeta.
//
// El fondo es el laboratorio, modelado en Blender: la cámara recorre las estaciones de la mesada
// (la heladera, la preparación, el kit, la computadora).
//   - Donde la escena importa va NÍTIDA y a pantalla completa: portada y separadores (con el título en
//     una tarjeta), y las diapositivas de los vidrios y de la radiografía con el camino del láser, con
//     rótulos sobre la imagen. El microscopio va como una foto vertical de la columna, también rotulada.
//   - Donde no, va desenfocada y lavada: detrás de videos, figuras y texto.
//
// Diseño: claro. Una familia tipográfica (Sitka), tinta sobre papel y rojo solo para el láser.

const fs = require("fs");
const path = require("path");
const pptxgen = require(process.env.PPTXGENJS || "pptxgenjs");

const REC = path.resolve(__dirname, "..", "recursos");
const LAB = path.join(REC, "laboratorio");
const CLIPS = path.join(process.env.PINZAS_DATOS || "C:/datos_pinzas", "PRESENTACION");
const SALIDA = process.env.SALIDA || path.resolve(__dirname, "..", "PINZAS ÓPTICAS - boceto.pptx");   // SALIDA=<otro .pptx> para no pisar uno que se editó a mano

// La presentación se edita en Drive: cada cambio se entrega como una diapositiva suelta, para pegarla allá.
//   SOLO=<parte del título>   arma un pptx con esa diapositiva nada más (las demás se descartan)
//   ROTULO=<texto>            con SOLO: el rótulo de sección de arriba, si en Drive la sección tiene otro número
const SOLO = process.env.SOLO || "";
const ROTULO = process.env.ROTULO || "";

const THEME = {
  name: "Pinzas ópticas",
  headFontFace: "Sitka Heading",
  bodyFontFace: "Sitka Text",
  colors: {
    dk1: "1C222B", // texto: tinta
    lt1: "E9E6E0", // fondo: papel
    dk2: "525B66", // texto secundario
    lt2: "FFFFFF", // tarjetas
    accent1: "D83A2B", // el láser
    accent2: "2A9D8F", // series de las figuras (ESTILO_FIGURAS.md)
    accent3: "E76F51",
    accent4: "4C72B0",
    accent5: "264653", // curva de ajuste
    accent6: "BFC2C4", // líneas finas
    hlink: "D83A2B",
    folHlink: "525B66",
  },
};

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 × 7.5 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Pinzas ópticas";
pres.subject = "Laboratorio 5 — movimiento browniano y caracterización de una trampa óptica";
const C = pres.SchemeColor;
const F = { fuerte: "Sitka Text Semibold", num: "Sitka Display", chico: "Sitka Small", mate: "Cambria Math" };
const W = 13.333, MX = 0.75, Y0 = 1.9; // ancho, margen, donde empieza el contenido

// con SOLO, las diapositivas que no se piden van a una presentación que no se escribe, y no hay secciones
const descarte = SOLO ? new pptxgen() : null;
if (SOLO) pres.addSection = () => {};
let elegidas = 0;
function nueva(masterName, sec, titulo) {
  if (!SOLO) return pres.addSlide({ masterName, sectionTitle: sec });
  if (!titulo.includes(SOLO)) return descarte.addSlide();
  elegidas += 1;
  return pres.addSlide({ masterName });
}

// ------------------------------------------------------------------ layouts
const TX = MX + 0.35; // el texto de portada y separadores va adentro de una tarjeta
pres.defineSlideMaster({
  title: "Foto",
  background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: TX, y: 1.0, w: 5.6, h: 1.1, fontSize: 54, color: C.text1, align: "left", valign: "top", margin: 0 }, text: "Título" } },
    { placeholder: { options: { name: "bajada", type: "body", x: TX, y: 2.25, w: 5.3, h: 1.1, fontSize: 18, color: C.text1, align: "left", valign: "top", margin: 0 }, text: "Bajada" } },
    { placeholder: { options: { name: "autores", type: "body", x: TX, y: 3.6, w: 5.6, h: 0.8, fontSize: 12.5, color: C.text2, align: "left", valign: "top", margin: 0 }, text: "Integrantes" } },
  ],
});
pres.defineSlideMaster({
  title: "Sección",
  background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "numero", type: "body", x: TX, y: 2.6, w: 3, h: 0.4, fontSize: 15, color: C.text2, align: "left", valign: "top", margin: 0 }, text: "00" } },
    { placeholder: { options: { name: "title", type: "title", x: TX, y: 2.98, w: 4.7, h: 1.6, fontSize: 36, color: C.text1, align: "left", valign: "top", margin: 0 }, text: "Sección" } },
    { placeholder: { options: { name: "bajada", type: "body", x: TX, y: 4.65, w: 4.6, h: 0.8, fontSize: 16, color: C.text2, align: "left", valign: "top", margin: 0 }, text: "Bajada" } },
  ],
});
pres.defineSlideMaster({
  title: "Contenido",
  background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "seccion", type: "body", x: MX, y: 0.5, w: 8, h: 0.28, fontSize: 10.5, fontFace: F.chico, color: C.text2, align: "left", valign: "top", margin: 0 }, text: "Sección" } },
    { placeholder: { options: { name: "title", type: "title", x: MX, y: 0.82, w: W - 2 * MX, h: 0.85, fontSize: 29, color: C.text1, align: "left", valign: "top", margin: 0 }, text: "Título" } },
  ],
  slideNumber: { x: W - MX - 0.6, y: 6.85, w: 0.6, h: 0.3, fontSize: 10, fontFace: F.chico, color: C.text2, align: "right" },
});

// ------------------------------------------------------------------ ayudas
function tamPng(ruta) {
  const b = Buffer.alloc(24);
  const fd = fs.openSync(ruta, "r");
  fs.readSync(fd, b, 0, 24, 0);
  fs.closeSync(fd);
  return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) };
}
function caber(ruta, c) {
  const t = tamPng(ruta);
  const k = Math.min(c.w / t.w, c.h / t.h);
  return { x: c.x, y: c.y, w: t.w * k, h: t.h * k };
}
function texto(s, t, o) {
  s.addText(t, Object.assign({ isTextBox: true, margin: 0, valign: "top", align: "left", color: C.text1, fontSize: 16, lineSpacingMultiple: 1.15 }, o));
}
const principal = (s, t, x, y, w, h = 1.3) => texto(s, t, { x, y, w, h, fontSize: 16 });
const secundario = (s, t, x, y, w, h = 1.1) => texto(s, t, { x, y, w, h, fontSize: 13.5, color: C.text2 });
function pie(s, t, x, y, w) {
  texto(s, t, { x, y, w, h: 0.6, fontSize: 11, fontFace: F.chico, color: C.text2 });
}
function tarjeta(s, x, y, w, h) {
  s.addShape(pres.ShapeType.rect, { x, y, w, h, fill: { color: C.background2, transparency: 12 }, line: { color: C.accent6, width: 0.5 } });
}
// una tarjeta de papel sobre una escena nítida: lleva el título o un texto
function papel(s, x, y, w, h) {
  s.addShape(pres.ShapeType.rect, { x, y, w, h, fill: { color: C.background1, transparency: 5 }, line: { type: "none" }, shadow: { type: "outer", color: "000000", opacity: 0.18, blur: 12, offset: 2, angle: 90 } });
}
function figura(s, rel, c, alt, epigrafe) {
  const ruta = path.join(REC, "figuras", rel);
  const g = caber(ruta, { x: c.x + 0.15, y: c.y + 0.15, w: c.w - 0.3, h: c.h - 0.3 });
  tarjeta(s, c.x, c.y, g.w + 0.3, g.h + 0.3);
  s.addImage(Object.assign({ path: ruta, altText: alt }, g));
  if (epigrafe) pie(s, epigrafe, c.x, g.y + g.h + 0.27, g.w + 0.3);
  return { x: c.x, y: c.y, w: g.w + 0.3, h: g.h + 0.3 };
}
function dato(s, x, y, w, valor, unidad, etiqueta, tam = 28) {
  const v = [{ text: valor, options: { fontFace: F.num, fontSize: tam, color: C.text1 } }];
  const u = { fontSize: tam * 0.5, color: C.text2 };
  if (unidad === "kBT") v.push({ text: " k", options: u }, { text: "B", options: Object.assign({ subscript: true }, u) }, { text: "T", options: u });
  else if (unidad) v.push({ text: " " + unidad, options: u });
  texto(s, v, { x, y, w, h: tam / 72 * 1.35, valign: "bottom" });
  texto(s, etiqueta, { x, y: y + tam / 72 * 1.35 + 0.08, w, h: 0.62, fontSize: 11.5, fontFace: F.chico, color: C.text2 });
}
function ecuacion(s, trozos, x, y, w, tam = 24) {
  const r = trozos.map((t) => typeof t === "string" ? { text: t, options: { fontFace: F.mate, fontSize: tam, italic: true } }
    : { text: t[0], options: Object.assign({ fontFace: F.mate, fontSize: tam, italic: true }, t[1]) });
  texto(s, r, { x, y, w, h: tam / 72 * 1.5, valign: "middle" });
}
function video(s, nombre, x, y, w, alt, aspecto = 0.8) {
  const tapa = fs.readFileSync(path.join(REC, "portadas de video", nombre + ".jpg")).toString("base64");
  s.addMedia({ type: "video", path: path.join(CLIPS, nombre + ".mp4"), cover: "image/jpeg;base64," + tapa, x, y, w, h: w * aspecto, altText: alt });
}
function rotular(s, nombre, c, tam = 11) {
  const j = JSON.parse(fs.readFileSync(path.join(REC, "esquemas", nombre + ".json"), "utf8"));
  for (const r of j.rotulos) {
    const lineas = r.texto.split("\n").length;
    const h = lineas * tam / 72 * 1.25 + 0.04, w = 2.7;
    const px = c.x + r.x * c.w, py = c.y + r.y * c.h;
    let o;
    if (r.donde === "arriba") o = { x: px - w / 2, y: py - h, align: "center" };
    else if (r.donde === "abajo") o = { x: px - w / 2, y: py, align: "center" };
    else if (r.donde === "derecha") o = { x: px, y: py - h / 2, align: "left" };
    else o = { x: px - w, y: py - h / 2, align: "right" };
    const color = r.color === "rojo" ? C.accent1 : r.color === "gris" ? C.text2 : C.text1;
    texto(s, r.texto, Object.assign(o, { w, h, fontSize: tam, fontFace: F.chico, color, valign: "middle", lineSpacingMultiple: 1.05 }));
  }
}
function contenido(sec, titulo, vista) {
  const s = nueva("Contenido", sec, titulo);
  // «tapa_inicio» y «tapa_final» son las imágenes de portada y de cierre (tapas.py), lavadas; el resto, vistas del laboratorio
  s.background = { path: vista.startsWith("tapa_") ? path.join(REC, "tapas", vista.slice(5) + "_fondo.jpg") : path.join(LAB, `lab_${vista}_fondo.jpg`) };
  s.addText(ROTULO || sec.replace(/^(\d\d) /, "$1   "), { placeholder: "seccion" });
  s.addText(titulo, { placeholder: "title" });
  return s;
}
function seccion(sec, titulo, bajada, vista) {
  const s = nueva("Sección", sec, titulo);
  s.background = { path: path.join(LAB, `lab_${vista}.jpg`) };
  papel(s, MX, 2.25, 5.4, 3.45);
  s.addText(sec.slice(0, 2), { placeholder: "numero" });
  s.addText(titulo, { placeholder: "title" });
  s.addText(bajada, { placeholder: "bajada" });
  return s;
}
// rótulos sobre una imagen: [texto, x e y del rótulo, x e y del punto, lado] en pulgadas de la diapositiva
function rotularImagen(s, rotulos) {
  for (const [t, tx, ty, px, py, lado] of rotulos) {
    const w = t.length * 0.088 + 0.24, h = 0.3;
    const derecha = lado !== "izq"; // el texto queda a la derecha de su ancla (tx, ty) o a la izquierda
    s.addShape(pres.ShapeType.line, { x: Math.min(tx, px), y: Math.min(ty, py), w: Math.abs(px - tx), h: Math.abs(py - ty), flipH: px < tx, flipV: py < ty, line: { color: C.text1, width: 0.75 } });
    s.addShape(pres.ShapeType.ellipse, { x: px - 0.04, y: py - 0.04, w: 0.08, h: 0.08, fill: { color: C.text1 }, line: { color: C.background2, width: 0.75 } });
    s.addText(t, { x: derecha ? tx : tx - w, y: ty - h / 2, w, h, margin: 0, shape: pres.ShapeType.rect, fill: { color: C.background2, transparency: 6 }, line: { color: C.accent6, width: 0.5 },
      fontSize: 11.5, fontFace: F.chico, color: C.text1, align: "center", valign: "middle" });
  }
}
// el render nítido a pantalla completa, con rótulos sobre la imagen
function nitida(sec, titulo, vista, rotulos) {
  const s = nueva("Contenido", sec, titulo);
  s.background = { path: path.join(LAB, `lab_${vista}.jpg`) };
  // una placa clara detrás del título, porque acá la imagen va nítida y puede haber algo oscuro debajo
  papel(s, MX - 0.25, 0.36, titulo.length * 0.185 + 0.75, 1.32);
  s.addText(ROTULO || sec.replace(/^(\d\d) /, "$1   "), { placeholder: "seccion" });
  s.addText(titulo, { placeholder: "title" });
  rotularImagen(s, rotulos);
  return s;
}
function ventanaCon(s, nombre, x, y, lado, titulo, sub) {
  s.addImage({ path: path.join(REC, "ventanas", nombre + ".png"), x, y, w: lado, h: lado, altText: `Ventana de 9 µm: ${titulo}, ${sub}` });
  texto(s, [{ text: titulo, options: { fontFace: F.fuerte, fontSize: 12.5, breakLine: true } }, { text: sub, options: { fontFace: F.chico, fontSize: 11.5, color: C.text2 } }], { x, y: y + lado + 0.1, w: lado + 0.3, h: 0.55 });
}
const pasoNumerado = (s, x, y, w, n, t, h = 0.85) => {
  texto(s, n, { x, y, w: 0.4, h: 0.4, fontFace: F.num, fontSize: 20, color: C.text2 });
  texto(s, t, { x: x + 0.5, y: y + 0.03, w: w - 0.5, h, fontSize: 14.5 });
};
const VID = 5.9; // ancho de los videos (alto = 0.8 × ancho)
const COL = { x: MX + VID + 0.65, w: W - MX - (MX + VID + 0.65) }; // la columna de texto al lado de un video

const S0 = "Portada", S1 = "01 Desarrollo experimental", S2 = "02 Del video a la trayectoria", S3 = "03 Movimiento browniano",
  S4 = "04 La pinza óptica", S5 = "05 Caracterización de la trampa", S6 = "Cierre";

// ================================================================== Portada
pres.addSection({ title: S0 });
{
  const s = nueva("Foto", S0, "Pinzas ópticas");
  s.background = { path: path.join(REC, "tapas", "inicio.jpg") };
  papel(s, MX, 0.65, 6.3, 3.95);
  s.addText("Pinzas ópticas", { placeholder: "title" });
  s.addText("Movimiento browniano de microesferas y caracterización de una trampa óptica", { placeholder: "bajada" });
  s.addText([
    { text: "Integrantes: completar", options: { breakLine: true } },
    { text: "Laboratorio 5  ·  Departamento de Física, FCEN, UBA  ·  2026" },
  ], { placeholder: "autores" });
  s.addNotes("COMPLETAR: integrantes, docentes y fecha.\nLa imagen no es un dibujo: son las trayectorias medidas de una grabación (LASER 5, 12/11, los primeros 150 s), hechas con presentación/armado/tapas.py. Cada línea azul es una microesfera libre arrastrada por el líquido, más marcada hacia donde terminó; el punto rojo es la partícula atrapada, en la posición del láser.\nEl resto de los fondos es el laboratorio, modelado en Blender (presentación/armado/laboratorio_blender.py). En la versión HTML esta portada se puede animar: las líneas creciendo en el tiempo.");
}

{
  const s = contenido(S0, "Objetivos", "tapa_inicio");
  principal(s, "Una pinza óptica es un láser muy enfocado que sostiene una partícula microscópica en un punto. Con el kit de pinzas ópticas y microesferas de látex en agua con glicerina nos propusimos tres cosas.", MX, Y0 - 0.05, 9.8, 1.3);
  const objetivos = [
    ["1", "Seguir a las partículas", "Ubicar el centro de cada microesfera en cada cuadro del video, mucho mejor que un píxel."],
    ["2", "Medir la difusión", "Estudiar el movimiento browniano de una microesfera libre y sacar de ahí el arrastre del líquido."],
    ["3", "Caracterizar la trampa", "Medir la rigidez y la forma del pozo en que el láser tiene a la partícula, por dos caminos."],
  ];
  const w = (W - 2 * MX - 2 * 0.7) / 3;
  objetivos.forEach(([n, t, d], i) => {
    const x = MX + i * (w + 0.7), y = Y0 + 1.9;
    s.addShape(pres.ShapeType.line, { x, y, w, h: 0, line: { color: C.accent6, width: 0.75 } });
    texto(s, n, { x, y: y + 0.2, w: 0.6, h: 0.45, fontFace: F.num, fontSize: 22, color: C.text2 });
    texto(s, t, { x, y: y + 0.75, w, h: 0.45, fontFace: THEME.headFontFace, fontSize: 20 });
    secundario(s, d, x, y + 1.35, w, 1.2);
  });
  s.addNotes("COMPLETAR / REVISAR contra la consigna de la práctica: los objetivos están escritos a partir de lo que hay en el análisis (seguimiento, objetivo 1: browniano, objetivos 2 y 3: potencial con patadas y con barrido de potencias).");
}

// ================================================================== 01 Desarrollo experimental
pres.addSection({ title: S1 });
seccion(S1, "Desarrollo experimental", "El equipo, los vidrios y la muestra.", "kit_lejos")
  .addNotes("Vista: el kit sobre su mesa óptica.");
const ROTULOS_KIT = JSON.parse(fs.readFileSync(path.join(__dirname, "rotulos_kit.json"), "utf8"));
{
  const s = contenido(S1, "El microscopio", "kit_lejos");
  const ancho = W / 2;
  s.addImage({ path: path.join(LAB, "lab_microscopio.jpg"), x: W - ancho, y: 0, w: ancho, h: 7.5, altText: "La columna del microscopio: cámara, lente de tubo, objetivo, muestra y LED" });
  rotularImagen(s, ROTULOS_KIT.microscopio);
  const w = W - ancho - MX - 0.7;
  principal(s, "El LED ilumina la muestra desde abajo. El objetivo y la lente de tubo forman la imagen en la cámara.", MX, Y0, w, 1.35);
  secundario(s, "La muestra es una gota de la suspensión, entre el portaobjetos y el cubreobjetos.", MX, Y0 + 1.55, w, 0.75);
  dato(s, MX, Y0 + 2.5, 1.9, "27", "µl", "Volumen de la gota");
  dato(s, MX + 2.4, Y0 + 2.5, 2.6, "≈ 3", "µm", "Diámetro nominal de las microesferas");
  s.addNotes("Render de la columna del microscopio del kit Thorlabs EDU-OT3, modelado con las fotos y la lista de componentes de Thorlabs: LED blanco con difusor, muestra, objetivo de 63× (NA 0.8, sin aceite, a 0.3 mm de la muestra), lente de tubo (f = 100 mm) y cámara. Los cubos negros de la derecha son del láser, que se presenta en la sección 04 junto con la platina con motores.\nLos rótulos son cuadros de texto y líneas: se pueden mover.\nFuente de la gota: docs/cuaderno_de_laboratorio.md («usamos 27 µl»; BROWNIANO 1 fue con otra muestra, 30 µl).\nCOMPLETAR / REVISAR: tamaño nominal de las microesferas y proporción de glicerina de la muestra (la receta anotada, 60 ml de agua y 65 ml de glicerina, no coincide con la difusión medida, que corresponde a ~25 % de glicerina; por eso no puse la proporción); versión del kit y cámara contra el equipo del laboratorio. Si hay una foto real del microscopio, puede ir acá.");
}
{
  const s = nitida(S1, "Vidrios limpios", "preparacion", ROTULOS_KIT.preparacion);
  const x = 8.4, w = 4.45;
  papel(s, x, 0.36, w, 2.05);
  texto(s, [
    { text: "Las muestras ya estaban preparadas: microesferas de látex en agua con glicerina. Nos tocó dejar los vidrios muy limpios.", options: { fontSize: 13.5, breakLine: true } },
    { text: "1", options: { fontFace: F.fuerte, color: C.text2 } }, { text: "   Portaobjetos y cubreobjetos al sonicador: el ultrasonido despega lo que tienen adherido.", options: { breakLine: true } },
    { text: "2", options: { fontFace: F.fuerte, color: C.text2 } }, { text: "   Enjuagarlos y dejarlos secar." },
  ], { x: x + 0.28, y: 0.54, w: w - 0.56, h: 2.0, fontSize: 12.5, lineSpacingMultiple: 1.2 });
  s.addNotes("COMPLETAR con el protocolo real: con qué se lava (detergente, alcohol, agua destilada), cuánto tiempo en el sonicador, cómo se seca. Lo único que tengo es que había que lavarlos muy bien, con sonicador, y que las muestras ya estaban preparadas.\nLa imagen es un render (se puede reemplazar por una foto real).");
}
{
  const s = contenido(S1, "Lo que ve la cámara", "kit_lejos");
  s.addImage({ path: path.join(REC, "campo_crudo.jpg"), x: MX, y: Y0, w: 5.5, h: 4.4, altText: "Un cuadro completo de la cámara, en color, sin procesar" });
  pie(s, "Un cuadro completo de la cámara tal como llega (BROWNIANO 2).", MX, Y0 + 4.52, 5.5);
  const x = MX + 5.5 + 0.75, w = W - MX - x;
  principal(s, "Cada microesfera es un anillo tenue de unos 35 píxeles de diámetro. El fondo cambia de una zona a otra más de lo que contrasta una partícula.", x, Y0 - 0.05, w, 1.35);
  dato(s, x, Y0 + 1.5, 2.6, "94.61", "nm/px", "Escala, medida con una retícula de 0.01 mm");
  dato(s, x + 3.0, Y0 + 1.5, 2.7, "121 × 97", "µm", "Campo de la cámara");
  dato(s, x, Y0 + 3.05, 2.6, "10 a 14", "cuadros/s", "Según la grabación");
  s.addNotes("Imagen: el cuadro 1800 de BROWNIANO 2, leído del TIFF original sin ningún proceso (presentación/armado/campo_crudo.py). Es el primer cuadro del tramo que se usa en los videos del análisis de imagen.\nFuentes: 0 - calibración y precisión/RESUMEN.md (escala 94.61 ± 0.04 nm/px, campo 121 × 97 µm, cuadros por segundo 10.02 / 12.50 / 13.13 / 13.75).");
}

// ================================================================== 02 Análisis de imagen
pres.addSection({ title: S2 });
seccion(S2, "Del video a la trayectoria", "Tres pasos para saber dónde está cada partícula, en cada cuadro.", "computadora")
  .addNotes("Vista: la computadora, con la cámara en una ventana al estilo de ThorCam (el cuadro es real, de BARRIDO POTENCIAS 8) y dos resultados del análisis.");
// varios videos en fila, cada uno con su leyenda debajo: [clip, nombre, qué se hizo]
function videosEnFila(s, items, w) {
  const hueco = Math.min(0.6, (W - 2 * MX - items.length * w) / (items.length - 1));
  items.forEach(([clip, nombre, t], i) => {
    const x = MX + i * (w + hueco);
    video(s, "analisis_" + clip, x, Y0, w, "Video del análisis de imagen: " + nombre);
    texto(s, [{ text: nombre + ".  ", options: { fontFace: F.fuerte } }, { text: t, options: { color: C.text2 } }],
      { x, y: Y0 + w * 0.8 + 0.14, w, h: 0.95, fontSize: 12, lineSpacingMultiple: 1.18 });
  });
}
const NOTA_ANALISIS = "Videos en C:/datos_pinzas/PRESENTACION/analisis_*.mp4: el MISMO tramo en todos (cuadros 1800 a 2039 de BROWNIANO 2, 24 s a tres veces la velocidad real, recorte de 640 × 512 px), elegido porque las cuatro partículas que se ven están solas todo el tiempo. Se hicieron con los bloques reales de la conversión (TouchDesigner/bloques) y los parámetros de datos/BROWNIANO 2/parametros.json (presentación/armado/pasos.py).";
{
  const s = contenido(S2, "Paso 1: limpiar la imagen", "computadora");
  videosEnFila(s, [
    ["1_crudo", "Crudo", "Así llega cada cuadro: 1280 × 1024 píxeles en color, 10 por segundo, con poco contraste y un fondo desparejo."],
    ["3_fondo", "Verde, sobre el fondo", "Se usa el canal verde y se lo divide por el fondo: la mediana de 51 cuadros, que es lo que no se mueve."],
    ["4_pasabanda", "Pasabanda", "Se saca lo más chico que 1.5 píxeles (el grano) y lo más grande que 60. Queda la imagen de trabajo."],
  ], 3.7);
  secundario(s, "El mismo tramo de video en todos los pasos: 24 s de una grabación sin láser, a tres veces la velocidad real.", MX, 6.2, 11.5, 0.5);
  s.addNotes(NOTA_ANALISIS + "\nEl verde es el canal con más luz; el láser se ve en el rojo y corre el centro de la partícula atrapada, por eso el rojo no se usa para medir. Con una partícula atrapada hay que rellenar el fondo en la zona del láser, porque si no la mediana la borra. El pasabanda es en el espacio de Fourier.");
}
{
  const s = contenido(S2, "Paso 2: encontrar las partículas", "computadora");
  videosEnFila(s, [
    ["5_anillo", "El problema", "En la imagen de trabajo cada microesfera es un anillo oscuro. Abajo, el brillo a lo largo de la línea punteada: baja dos veces, una por cada lado del anillo. Ningún punto dice «acá está»."],
    ["5_realce", "El realce", "Se invierte la imagen y se la desenfoca al tamaño de una partícula: 17 píxeles de radio, el único dato que le damos. Las dos bajadas se funden en una sola montaña, con la cima en el medio del anillo."],
    ["6_deteccion", "La detección", "En el realce de toda la imagen se busca la cima de cada montaña. Si supera 12 veces el ruido, ahí hay una partícula (el punto). Da la posición con un píxel de precisión."],
  ], 3.7);
  secundario(s, "Este paso solo dice dónde hay una partícula. El centro fino y el radio se miden en el paso 3.", MX, 6.45, 11.5, 0.4);
  s.addNotes(NOTA_ANALISIS + "\nLos dos primeros videos amplían la misma partícula (la 22, la del recuadro del tercer video): es la que está mejor en foco. Se mueve menos que las otras (paso de 1.3 px por cuadro contra 2.1 a 2.5, y casi sin deriva), así que probablemente esté cerca del vidrio.\nRealce: diferencia de gaussianas sobre la imagen invertida (anchos 0.6 R y 1.5 R, con R = 17 px, el radio de la partícula en la imagen, que es un parámetro de la conversión): lo que mide como una partícula sobrevive, el grano fino y el fondo se cancelan. El resultado se lee en veces el ruido. Sirve para encontrar las partículas, no para medirlas: el suavizado borra el borde.\nDetección: máximos locales del realce por encima de 12 veces el ruido. Todo es en dos dimensiones: el corte a lo largo de una línea es solo para mostrarlo. Un píxel es una cima si es el mayor de un cuadrado de 35 × 35 píxeles centrado en él (2 R de lado), así que dos cimas quedan a más de R una de otra. De acá no sale ningún radio: la conversión usa siempre R = 17 px.");
}
{
  const s = contenido(S2, "Paso 3: medir el centro y seguirlas", "computadora");
  videosEnFila(s, [
    ["7_centro", "Centro y radio", "El centro se calcula con el gradiente de brillo: en cada punto del anillo el brillo cambia en una dirección (las líneas), y todas se cruzan en el centro (la cruz). El radio es la distancia al centro donde el brillo cambia más rápido: el borde (el círculo). Cada cuadradito es un píxel: 94.6 nm."],
    ["8_trayectorias", "Trayectorias", "Las detecciones de cuadros seguidos se enlazan, eligiendo la asignación que hace mínima la distancia total. Si dos partículas se tocan, esos cuadros no se usan."],
  ], 4.9);
  s.addNotes(NOTA_ANALISIS + "\nCentro de simetría radial: el punto que mejor alinea todos los gradientes de intensidad (Parthasarathy, Nature Methods, 2012); usa todos los píxeles del recorte, pesados por el gradiente, y por eso sale mucho mejor que un píxel. Se mide sobre la imagen de trabajo, no sobre el realce. En el video se dibujan doce de esas direcciones, tomadas sobre el borde. \nEl radio se mide DESPUÉS del centro y no hace falta para seguir a la partícula: codigo/medir_radios.py toma el perfil radial alrededor del centro ya medido (mediana de 30 cuadros por partícula) y busca la distancia a la que el anillo oscuro, yendo hacia afuera, vuelve a la mitad de su profundidad (datos/BROWNIANO 2/radios.csv): es el borde exterior, prácticamente donde el brillo cambia más rápido. REVISAR la frase de la diapositiva («donde el brillo cambia más rápido») contra esa definición. Se usa para clasificar las partículas por tamaño.\nLos cuadros marcados como colisión no entran en ningún análisis.");
}
{
  const s = contenido(S2, "El centro se mide con decenas de nanómetros de error", "computadora");
  const g = figura(s, "0 - calibración y precisión/quieta_en_el_tiempo.png", { x: MX, y: Y0, w: 7.4, h: 4.4 }, "Posición medida de una partícula pegada al vidrio a lo largo del tiempo",
    "Posición medida de una partícula pegada al vidrio. Como no se mueve, lo que se ve es el error de medición.");
  const x = MX + g.w + 0.65, w = W - MX - x;
  dato(s, x, Y0 - 0.05, w, "16 a 47", "nm", "Error del centro por cuadro, partícula pegada al vidrio");
  dato(s, x, Y0 + 1.5, w, "19 a 39", "nm", "Partícula atrapada");
  dato(s, x, Y0 + 3.05, w, "94.6", "nm", "Lo que mide un píxel");
  s.addNotes("Fuente: 0 - calibración y precisión/RESUMEN.md y REPORTE resolución y precisión.md. Partícula libre: de menos de 20 a 95 nm (mediana 55), según el foco.\nREVISAR que la figura elegida sea la que mejor lo muestra (hay también error_libres, corrimientos y particula_en_pixeles).");
}

// ================================================================== 03 Browniano
pres.addSection({ title: S3 });
seccion(S3, "Movimiento browniano", "Sin láser, la partícula camina al azar.", "particulas")
  .addNotes("Vista: una cubeta de vidrio con microesferas en suspensión, de muy cerca. Es una licencia: las de verdad miden 3 µm y la suspensión se ve lechosa; acá están agrandadas.");
{
  const s = contenido(S3, "Sin láser, la partícula camina al azar", "particulas");
  const lado = 4.95;
  video(s, "caminata_al_azar", MX, Y0 - 0.1, lado, "Animación: doce microesferas libres que salen del mismo punto y se abren", 1);
  const x = MX + lado + 0.7, w = W - MX - x;
  principal(s, "El líquido la empuja todo el tiempo y en todas las direcciones. Cada paso es independiente del anterior.", x, Y0, w, 1.0);
  secundario(s, "Doce microesferas libres, dibujadas desde un mismo punto de partida. Son trayectorias medidas: un minuto, pasado seis veces más rápido.", x, Y0 + 1.15, w, 1.1);
  ecuacion(s, ["⟨Δr²(τ)⟩ = 4 D τ"], x, Y0 + 2.5, w, 28);
  secundario(s, "El desplazamiento cuadrático medio crece en línea recta con el retardo τ. La pendiente da el coeficiente de difusión D.", x, Y0 + 3.25, w, 1.0);
  s.addNotes("Video: C:/datos_pinzas/PRESENTACION/caminata_al_azar.mp4 (presentación/armado/caminata_al_azar.py). Doce partículas libres de tamaño nominal del 12/11: las seis trayectorias más largas de BROWNIANO 2 y las seis de LASER 5 (lejos del láser). De cada una, el primer tramo de 60 s sin huecos, sin su deriva (una recta ajustada a toda su trayectoria) y trasladado al origen.\nEn la versión HTML esta animación se puede hacer en vivo.");
}
{
  const s = contenido(S3, "El líquido también se mueve: browniano con deriva", "particulas");
  const g = figura(s, "1 - movimiento browniano/con_y_sin_deriva.png", { x: MX, y: Y0, w: 7.3, h: 4.6 }, "Trayectoria de una microesfera tal como se mide, arrastrada por el líquido, y la misma sin la deriva",
    "La misma microesfera durante 60 s: como se la mide y después de restarle la deriva.");
  const x = MX + g.w + 0.65, w = W - MX - x;
  ecuacion(s, ["x(t) = v t + browniano"], x, Y0 - 0.05, w, 22);
  ecuacion(s, ["⟨Δr²(τ)⟩ = 4 D τ + v² τ²"], x, Y0 + 0.65, w, 22);
  secundario(s, "El líquido arrastra a todas las partículas con una velocidad v, de unos 0.3 µm/s. A retardos cortos manda la difusión; pasados unos segundos, la deriva.", x, Y0 + 1.5, w, 1.3);
  principal(s, "Por eso a cada trayectoria se le resta su recta antes de medir D.", x, Y0 + 3.1, w, 0.9);
  s.addNotes("Figura: partícula 8 de BROWNIANO 2, 60 s; su deriva es de 0.27 µm/s (figuras_presentacion.py, con_y_sin_deriva). Las partículas nominales de esa grabación derivan entre 0.24 y 0.31 µm/s (columna v_um_s de 1 - movimiento browniano/resultados/todas_particulas.csv).\nCon la deriva, cada coordenada es x(t) = v_x t + browniano, y el desplazamiento cuadrático medio suma un término balístico: 4 D τ + v² τ². Los dos términos se igualan en τ = 4D/v² ≈ 3 s (con D = 0.076 µm²/s y v = 0.3 µm/s); el ajuste de D usa retardos mucho más cortos y, además, la trayectoria sin su recta.\nREVISAR si en la charla quieren contar las otras formas de sacar la deriva que se probaron (1 - movimiento browniano/resultados/resumen.csv, seis métodos).");
}
{
  const s = contenido(S3, "El desplazamiento cuadrático medio crece en línea recta", "particulas");
  const g = figura(s, "1 - movimiento browniano/msd_promedio.png", { x: MX, y: Y0, w: 7.6, h: 4.5 }, "Desplazamiento cuadrático medio contra el retardo para partículas nominales, intermedias y chicas, con sus ajustes lineales",
    "MSD promedio de las partículas libres del 12/11, por radio aparente: grandes de 1.6 a 2.1 µm, medianas de 1.2 a 1.6 µm y chicas hasta 1.2 µm. Las rectas son ajustes lineales.");
  const x = MX + g.w + 0.65, w = W - MX - x;
  dato(s, x, Y0 - 0.05, w, "0.97 a 1.02", "", "Pendiente en escala log-log. Un browniano da 1");
  dato(s, x, Y0 + 1.5, w, "0.076 ± 0.003", "µm²/s", "D de las partículas grandes (12/11)");
  dato(s, x, Y0 + 3.05, w, "0.26 ± 0.02", "µm²/s", "D de las chicas: más de tres veces más rápido");
  s.addNotes("Fuente: 1 - movimiento browniano/RESUMEN.md y figuras/todas las grabaciones/. 102 trayectorias nominales el 12/11; el 19/11 dan 0.091 ± 0.004 µm²/s (hay figura msd_promedio_19-11).\nLas rectas de la figura son un ajuste lineal pesado a los puntos dibujados (figuras_presentacion.py).");
}
{
  // el texto a la izquierda y la figura a la derecha, como la diapositiva del MSD que la precede en Drive
  const s = contenido(S3, "Stokes–Einstein: de la difusión a la viscosidad del medio", "particulas");
  const wt = 5.3, xf = MX + wt + 0.55, sub = { subscript: true };
  ecuacion(s, ["D = k", ["B", sub], "T / (6π η (R", ["ap", sub], " − δ))"], MX, Y0 - 0.05, wt, 24);
  principal(s, [{ text: "Por la difracción, en la imagen las partículas se ven más grandes de lo que son: al radio aparente R" }, { text: "ap", options: sub },
    { text: " hay que restarle un borde δ." }], MX, Y0 + 0.7, wt, 0.9);
  principal(s, "Así, 1/D es una recta en el radio aparente: la pendiente da η y el corte con el eje, δ.", MX, Y0 + 1.75, wt, 0.6);
  dato(s, MX, Y0 + 2.7, wt, "2.2 ± 0.1", "mPa·s", "Viscosidad del medio (agua a 23 °C: 0.94 mPa·s)", 24);
  dato(s, MX, Y0 + 3.65, wt, "0.49 ± 0.05", "µm", "Lo que la difracción agranda el radio que vemos", 24);
  figura(s, "1 - movimiento browniano/viscosidad_stokes_einstein.png", { x: xf, y: Y0, w: W - MX - xf, h: 4.5 }, "La inversa del coeficiente de difusión contra el radio aparente: tres nubes de partículas, chicas, medianas y grandes, y sus tres promedios sobre una recta que corta el eje del radio en 0.5 micrones",
    "Inversa del coeficiente de difusión contra el radio aparente, muestra del 12/11. Los puntos chicos son cada partícula; los grandes, el promedio de cada tamaño.");
  s.addNotes("Stokes–Einstein: D = k_BT / (6πηR). El radio que se mide en la imagen (aparente) incluye el anillo de difracción, así que el real es R = R_ap − δ y queda 1/D = (6πη / k_BT)(R_ap − δ): una recta en R_ap, con pendiente 6πη / k_BT y corte en δ. "
    + "Cada partícula libre del 12/11 tiene su D (137 en la figura: 102 grandes, 22 medianas y 13 chicas; error típico de cada D, 11 %). La recta se ajusta a los tres promedios (D medio y radio aparente medio de cada tamaño): "
    + "η = 2.17 ± 0.10 mPa·s, δ = 0.49 ± 0.05 µm, con T = 23 ± 3 °C supuesta. Pasa por los tres puntos dentro de sus errores, pero son tres puntos para dos parámetros: el error es optimista. Con ese δ, una partícula de 1.5 µm de radio se ve de 2.0 µm.\n"
    + "Por qué no se ajusta partícula por partícula: el radio aparente de cada una baila unos 0.2 µm con el foco, casi el ancho de cada grupo, y dentro de un mismo tamaño D no depende del radio aparente. Ese ruido en el eje horizontal aplasta la recta (da η de 1.7 a 2.0 y δ de 0.2 a 0.3 según cómo se pese). "
    + "Promediando por franjas de radio en vez de por tamaño da 2.1 ± 0.2 mPa·s y 0.51 ± 0.10 µm. Una partícula grande con 1/D = 47 queda fuera del gráfico.\n"
    + "Chequeo sin ajuste: con las grandes y su radio nominal (1.5 µm), η = k_BT / (6πRD) da 1.9 mPa·s. Es una viscosidad «efectiva»: si las partículas están cerca del vidrio, incluye el frenado de la pared.\n"
    + "Es el doble que el agua (0.94 mPa·s a 23 °C): la de agua con unos 25 a 30 % de glicerina. REVISAR: la receta anotada el 12/11 (65 ml de glicerina + 60 ml de agua, 58 %) daría 8.4 mPa·s; no coincide (1 - movimiento browniano/DUDAS.md, pregunta 1).\n"
    + "Figura: figuras_presentacion.py, viscosidad_stokes_einstein.");
}
{
  const s = contenido(S3, "Los pasos son gaussianos e independientes", "particulas");
  const g = figura(s, "1 - movimiento browniano/histograma_pasos.png", { x: MX, y: Y0, w: 7.6, h: 4.5 }, "Histograma de los desplazamientos entre cuadros, con una gaussiana",
    "Histograma de los pasos entre cuadros de la muestra del 12/11, cada paso dividido por el desvío de su partícula.");
  const x = MX + g.w + 0.65, w = W - MX - x;
  dato(s, x, Y0 - 0.05, w, "254", "trayectorias", "Partículas libres, de 14 grabaciones");
  dato(s, x, Y0 + 1.5, w, "1.00 ± 0.02", "", "Dy / Dx: difunden igual en las dos direcciones");
  dato(s, x, Y0 + 3.05, w, "+0.002", "", "Correlación entre partículas: no se mueven juntas");
  s.addNotes("Fuente: 1 - movimiento browniano/RESUMEN.md y resultados/todas_histograma_pasos.csv. El histograma tiene algo más de cola que una gaussiana (curtosis 0.35 a 0.5); en trozos de 6 s es gaussiano.");
}
{
  const s = contenido(S3, "Con pasos más largos, la gaussiana se achata", "particulas");
  const g = figura(s, "1 - movimiento browniano/pasos_segun_retardo.png", { x: MX, y: Y0, w: 7.6, h: 4.7 }, "Histogramas de lo que se mueve una partícula en 0.1, 0.4 y 1.6 segundos: tres campanas, cada vez más anchas y más bajas",
    "Cuánto se mueven, en x o en y, las partículas grandes (radio aparente de 1.6 a 2.1 µm) en 0.1, 0.4 y 1.6 s, con la gaussiana del mismo desvío.");
  const x = MX + g.w + 0.65, w = W - MX - x;
  ecuacion(s, ["σ² = 2 D Δt"], x, Y0 - 0.05, w, 26);
  principal(s, "El ancho crece como la raíz del tiempo: con pasos 4 veces más largos, la campana es el doble de ancha y la mitad de alta.", x, Y0 + 0.75, w, 1.5);
  dato(s, x, Y0 + 2.45, w, "0.14 → 0.26 → 0.51", "µm", "Desvío medido a 0.1, 0.4 y 1.6 s: se duplica cada vez", 21);
  s.addNotes("Las 21 partículas grandes del 12/11 (radio aparente de 1.6 a 2.1 µm) de las grabaciones a 10 cuadros por segundo; a cada una se le resta su deriva (una recta) y se mira cuánto se movió en 1, 4 y 16 cuadros (unos 26 000 desplazamientos de cada uno). "
    + "Desvíos medidos: 0.135, 0.259 y 0.506 µm. Con D = 0.076 µm²/s, √(2DΔt) da 0.123, 0.246 y 0.493 µm: lo que sobra es el error de localización, que suma siempre lo mismo y por eso pesa más en el paso corto. "
    + "Las curvas son la gaussiana del desvío de cada histograma, no un ajuste.\nFigura: figuras_presentacion.py, pasos_segun_retardo.");
}
{
  const s = contenido(S3, "De la difusión sale el arrastre, la vara para medir fuerzas", "particulas");
  const g = figura(s, "1 - movimiento browniano/D_vs_radio.png", { x: MX, y: Y0, w: 7.3, h: 4.5 }, "Coeficiente de difusión contra el radio aparente de las partículas",
    "Coeficiente de difusión contra el radio aparente. Las partículas más chicas difunden más rápido.");
  const x = MX + g.w + 0.65, w = W - MX - x;
  ecuacion(s, ["D = k", ["B", { subscript: true }], "T / γ"], x, Y0 - 0.05, w, 26);
  secundario(s, "La misma fricción que frena a la partícula fija cuánto difunde. Para una esfera, γ = 6πηR.", x, Y0 + 0.65, w, 0.9);
  dato(s, x, Y0 + 1.75, w, "5.0 ± 0.2", "× 10⁻⁸ N·s/m", "Arrastre γ de las partículas grandes");
  principal(s, "Con γ medido, una velocidad se convierte en una fuerza.", x, Y0 + 3.3, w, 0.9);
  s.addNotes("Fuente: RESUMEN.md de los objetivos 1 y 2 (γ = (5.0 ± 0.2) × 10⁻⁸ N·s/m, de las libres de la misma muestra). Viscosidad efectiva 1.6 a 1.9 mPa·s.");
}

// ================================================================== 04 La pinza
pres.addSection({ title: S4 });
seccion(S4, "La pinza óptica", "Se prende el láser.", "kit_encendido")
  .addNotes("Vista: el kit con el haz prendido. En el aire el haz no se vería así; está dibujado para que se entienda el camino.");
{
  const s = nitida(S4, "El camino del láser", "radiografia", ROTULOS_KIT.radiografia);
  s.addNotes("El kit entero con las carcasas transparentes (la «radiografía») y el láser prendido. En rojo, el láser; en amarillo muy tenue, la luz del LED, que atraviesa el dicroico y forma la imagen en la cámara. «30 mW» en el controlador son 4.80 mW medidos. El haz sale fino del diodo; la lente de 20 mm lo enfoca en un punto (ahí brilla más); se abre hasta la de 100 mm, que lo colima cinco veces más ancho y más tenue; los dos espejos a 45° lo suben; la placa dicroica, dentro del cubo, lo refleja hacia abajo y el objetivo lo concentra en la muestra. La platina mueve la muestra en X e Y con motores (Z es a mano): con ellos se dan las patadas de la sección 05. Los controladores van adelante: dos de motores y el del láser. La luz blanca del LED hace el camino inverso: atraviesa el dicroico y la lente de tubo forma la imagen en la cámara; un filtro corta el láser que vuelve.\nLos haces están dibujados: en el aire no se verían. El ancho sigue a las lentes (f = 20 y 100 mm: ×5); la pérdida en cada espejo es inventada, para que se note.\nDiodo L658P040 (658 nm, 40 mW), dicroico pasa-cortos de 605 nm, filtro de 650 nm delante de la cámara.\nCalibración de potencia del 19/11: 30 → 4.80, 25 → 4.27, 20 → 3.15, 15 → 1.83, 5 → 0.0044 mW. COMPLETAR dónde se midió.");
}
{
  const s = contenido(S4, "La luz enfocada atrae a la partícula hacia el foco", "kit_encendido");
  const c = { x: MX, y: Y0, w: 8.2, h: 8.2 * 0.46 };
  tarjeta(s, c.x - 0.15, c.y - 0.15, c.w + 0.3, c.h + 0.3);
  s.addImage(Object.assign({ path: path.join(REC, "esquemas", "trampa.png"), altText: "Esquema: partícula corrida del foco de un haz enfocado, con la fuerza de gradiente hacia el foco, y el pozo de potencial" }, c));
  rotular(s, "trampa", c, 11);
  ecuacion(s, ["F = −κ x", ["        U = ½ κ x²", {}]], MX, 6.05, 6, 24);
  const x = MX + 8.2 + 0.6, w = W - MX - x;
  const bloque = (y, t, d) => {
    texto(s, t, { x, y, w, h: 0.32, fontFace: F.fuerte, fontSize: 14 });
    secundario(s, d, x, y + 0.36, w, 1.05);
  };
  bloque(Y0 - 0.1, "Gradiente", "Una partícula con más índice que el líquido es atraída hacia donde la luz es más intensa: el foco.");
  bloque(Y0 + 1.45, "Dispersión", "La presión de radiación la empuja a lo largo del haz. Con el haz muy enfocado gana el gradiente.");
  bloque(Y0 + 3.0, "Un resorte de luz", "Cerca del centro la fuerza es proporcional al apartamiento. Medir la trampa es medir κ y la forma del pozo.");
  s.addNotes("Esquema propio (presentación/armado/esquemas.py); los rótulos son cuadros de texto. El pozo dibujado es gaussiano con el ancho que se midió (1.18 µm); la línea punteada es la parábola del centro.");
}
{
  const s = contenido(S4, "Con el láser prendido, la partícula queda en el foco", "kit_encendido");
  video(s, "atrapada", MX, Y0, VID, "Video: las microesferas libres se van con el líquido y la atrapada se queda quieta bajo el láser");
  const lado = 2.45, x2 = COL.x + lado + 0.45;
  ventanaCon(s, "libre_4", COL.x, Y0, lado, "Libre", "140 s sin láser");
  ventanaCon(s, "trampa_4.85mW", x2, Y0, lado, "Atrapada", "60 s a 4.85 mW");
  principal(s, "Dos trayectorias medidas, a la misma escala. En la trampa la posición se dispersa unos 60 nm: 25 veces menos que el radio de la partícula.", COL.x, Y0 + lado + 0.9, COL.w, 1.2);
  s.addNotes("Video: atrapada.mp4 (LASER 5, los primeros 120 s, ×11, campo de 91 × 73 µm). Las partículas libres se van con el líquido y dejan dibujada su trayectoria; la atrapada, bajo el punto rojo del láser, no se mueve. La potencia baja por escalones de 30 s (4.80, 4.27, 3.15 y 1.83 mW reales) y sigue atrapada. Es la misma grabación de la portada.\nVentanas de 9 µm de lado (barra: 2 µm; círculo: contorno de la partícula, radio 1.5 µm). Libre: partícula 1 de BROWNIANO 2 con la deriva restada. Atrapada: BARRIDO POTENCIAS 8 a 4.85 mW, desvío de 62 nm en x, que incluye el error de medición (19 a 39 nm).");
}
{
  const s = contenido(S4, "Con la trampa: browniano en un potencial", "kit_encendido");
  const g = figura(s, "3 - potencial con barrido de potencias/msd_libre_y_atrapada.png", { x: MX, y: Y0, w: 7.3, h: 4.6 }, "Desplazamiento cuadrático medio teórico de una partícula libre y de una atrapada",
    "Teoría, con los valores medidos. La libre no deja de alejarse; la atrapada llega hasta donde la deja el resorte.");
  const x = MX + g.w + 0.65, w = W - MX - x;
  ecuacion(s, ["γ dx/dt = −κ x + ξ(t)"], x, Y0 - 0.05, w, 22);
  ecuacion(s, ["Var(x) = k", ["B", { subscript: true }], "T / κ", ["        τ", {}], ["c", { subscript: true }], " = γ / κ"], x, Y0 + 0.65, w, 22);
  secundario(s, "La trampa es un resorte y el líquido sigue empujando. Hasta unos 28 ms la partícula difunde como si estuviera libre; después el resorte la frena y no se aleja más que unos 50 nm.", x, Y0 + 1.5, w, 1.45);
  principal(s, "Medir cuánto tiembla es medir la rigidez κ.", x, Y0 + 3.25, w, 0.9);
  s.addNotes("Figura teórica (figuras_presentacion.py, msd_libre_y_atrapada), no son datos: libre, 2 D τ por eje; atrapada, (2 kT/κ)(1 − exp(−τ/τ_c)), el proceso de Ornstein–Uhlenbeck. Valores: D = 0.076 µm²/s (nominales del 12/11), κ = 1.8 pN/µm y γ = 5.0 × 10⁻⁸ N·s/m (objetivo 2), de donde τ_c = γ/κ = 28 ms y √(kT/κ) = 48 nm.\nLa ecuación es la de Langevin sin inercia: roce, resorte y la fuerza al azar ξ(t) del líquido. La distribución de posiciones es la de Boltzmann, gaussiana de varianza kT/κ: de ahí sale el método del barrido de potencias (sección 05). La cámara tarda 76 a 100 ms por cuadro, más que τ_c a potencia alta: por eso hay que corregir la exposición.\nREVISAR si prefieren mostrar datos (la autocorrelación o el espectro de 3 - potencial con barrido de potencias/figuras/método/).");
}

// ================================================================== 05 Caracterización
pres.addSection({ title: S5 });
seccion(S5, "Caracterización de la trampa", "Cerca del centro, con el temblor térmico. Lejos, con patadas.", "controladores")
  .addNotes("Vista: el kit completo con el láser prendido.");
{
  const s = contenido(S5, "Cerca del centro: bajar la potencia y mirar cuánto tiembla", "controladores");
  video(s, "barrido de potencia", MX, Y0, VID, "Video acelerado: la potencia baja por escalones y al apagar el láser la partícula se va");
  principal(s, "Con la platina quieta, la agitación térmica mueve a la partícula alrededor del centro. Cuanto más floja la trampa, más se aleja.", COL.x, Y0, COL.w, 1.25);
  ecuacion(s, ["κ = k", ["B", { subscript: true }], "T / Var(x)"], COL.x, Y0 + 1.3, COL.w, 26);
  const lado = 1.52, hueco = (COL.w - 3 * lado) / 2;
  [["trampa_4.85mW", "4.85 mW", "σ = 62 nm"], ["trampa_2.31mW", "2.31 mW", "σ = 90 nm"], ["trampa_1.56mW", "1.56 mW", "σ = 127 nm"]].forEach((v, i) => {
    ventanaCon(s, v[0], COL.x + i * (lado + hueco), Y0 + 2.2, lado, v[1], v[2]);
  });
  s.addNotes("Video: barrido de potencia.mp4 (BARRIDO POTENCIAS 8 hasta los 211 s, ×15). Al apagar el láser, la partícula se va: el trazo es la trayectoria de esa misma partícula. El video termina ahí porque un segundo después llega otra partícula a la zona de la trampa.\nLas tres ventanas: posiciones medidas en cada escalón (misma escala, 9 µm). σ es el desvío de x tal cual se mide; para la rigidez se le resta el error de medición y se corrige el promedio de la cámara durante la exposición (30.5 ms).\nFuente: 3 - potencial con barrido de potencias/RESUMEN.md.");
}
{
  const s = contenido(S5, "De dónde estuvo la partícula sale la forma del pozo", "controladores");
  const w = (W - 2 * MX - 0.5) / 2;
  const g1 = figura(s, "3 - potencial con barrido de potencias/histograma_posiciones.png", { x: MX, y: Y0 - 0.1, w, h: 4.0 }, "Histograma de las posiciones de la partícula atrapada, con una gaussiana",
    "Dónde estuvo la partícula en un escalón de 30 s, a 4.80 mW.");
  const g2 = figura(s, "3 - potencial con barrido de potencias/potencial_cerca.png", { x: MX + w + 0.5, y: Y0 - 0.1, w, h: 4.0 }, "Potencial en unidades de kT contra la posición, a tres potencias, con parábolas ajustadas",
    "El pozo que sale de cada histograma, a tres potencias.");
  ecuacion(s, ["U(x) = −k", ["B", { subscript: true }], "T ln P(x)"], MX, 6.25, 4.6, 22);
  principal(s, "Donde pasa más tiempo, el pozo es más hondo. Cerca del centro es una parábola: un resorte.", MX + 4.9, 6.25, W - 2 * MX - 4.9 - 0.8, 0.75);
  s.addNotes("Histograma: LASER 5, eje x, primer escalón («30 mW» en el display, 4.80 mW reales), resultados/potencia_histograma_LASER_5_x_30mW.csv. Potencial: BARRIDO POTENCIAS 8, eje x, resultados/ocho_potencial_BARRIDO_POTENCIAS_8_x.csv.\nLa forma es parabólica hasta donde llega el movimiento térmico (2 a 5 kT), los dos días (3 - potencial con barrido de potencias/RESUMEN.md). Para la rigidez no se ajusta la parábola: se usa la varianza, después de restar el error de medición y corregir la exposición de la cámara.");
}
{
  const s = contenido(S5, "La rigidez es proporcional a la potencia", "controladores");
  const g = figura(s, "3 - potencial con barrido de potencias/rigidez_potencia.png", { x: MX, y: Y0, w: 7.6, h: 4.5 }, "Rigidez de la trampa contra la potencia real, con el ajuste lineal por el origen",
    "Rigidez en x contra la potencia real, ocho barridos. Recta por el origen ajustada a los 16 escalones limpios del 19/11. Marcador hueco: escalón que no se usa.");
  const x = MX + g.w + 0.65, w = W - MX - x;
  dato(s, x, Y0 - 0.05, w, "0.228 ± 0.011", "pN/µm/mW", "Pendiente en x (19/11), entre 1.56 y 4.85 mW");
  dato(s, x, Y0 + 1.5, w, "0.276 ± 0.013", "pN/µm/mW", "Pendiente en y");
  secundario(s, "Todos los barridos están en potencia real, con la calibración del display.", x, Y0 + 3.1, w, 0.9);
  s.addNotes("Fuente: 3 - potencial con barrido de potencias/RESUMEN.md. La medición se repite dentro de un 18 %.");
}
{
  const s = contenido(S5, "¿Cómo ajustamos una distribución de probabilidad?", "controladores");
  // Acá no hay texto gris ni de color claro: sobre el fondo no se lee. Todo va en tinta, de 13 pt o más.
  const recto = { italic: false }; // ln y argmax van derechos. El sombrero de θ̂ va en Sitka: en Cambria Math PowerPoint lo corre a la derecha
  const FIG = "3 - potencial con barrido de potencias/";
  const MAS = "2E7D55", MENOS = "9A5F0C"; // a favor y en contra: el verde y el ocre de las figuras, oscurecidos para que se lean

  // lo común a las dos opciones: el modelo
  texto(s, "En los dos casos, primero un modelo:", { x: MX, y: 1.74, w: 3.9, h: 0.42, fontSize: 16, valign: "middle" });
  ecuacion(s, ["P(x | θ),   θ = (μ, σ)"], MX + 3.95, 1.74, 2.8, 20);
  texto(s, [{ text: "Para la trampa, una gaussiana: σ² = k" }, { text: "B", options: { subscript: true } }, { text: "T/κ." }], { x: MX + 7.0, y: 1.74, w: W - 2 * MX - 7.0, h: 0.42, fontSize: 14, valign: "middle" });

  // una columna por opción: raya, número y nombre, qué hace, sus fórmulas, la figura con los mismos datos, y a favor / en contra
  const hueco = 0.5, wc = (W - 2 * MX - hueco) / 2, y0 = 2.38;
  const formula = [{ text: "σ" }, { text: "θ", options: { subscript: true } }, { text: "² ≈ −1/(∂²" }, { text: " ln ", options: recto }, { text: "ℒ/∂θ²)" }]
    .map((r) => ({ text: r.text, options: Object.assign({ fontFace: F.mate, italic: true }, r.options) }));
  const opciones = [
    { n: "1", titulo: "Ajustar un histograma",
      que: "Contar en bines Δx y ajustar por cuadrados mínimos.",
      formulas: (x, y) => ecuacion(s, ["n", ["k", { subscript: true }], " ≈ N P(x", ["k", { subscript: true }], " | θ) Δx"], x, y, wc, 17),
      figura: "histograma_segun_bines.png", alt: "Las mismas posiciones en un histograma de bines de 50 nm y en otro de bines de 8 nm, cada uno con su gaussiana ajustada",
      puntos: [[MAS, "Muestra si el modelo describe los datos."],
        [MENOS, "Depende de los bines: σ = 44.7 o 38.3 nm."],
        [MENOS, "Con pocas cuentas por bin, error mal definido."],
        [MENOS, "Agrupar pierde información."]] },
    { n: "2", titulo: "Máxima verosimilitud",
      que: "Elegir el θ que maximiza ℒ, la probabilidad de lo medido.",
      formulas: (x, y) => {
        ecuacion(s, ["ℒ(θ) = ∏ P(x", ["i", { subscript: true }], " | θ)"], x, y, 2.7, 17);
        ecuacion(s, [["θ̂", { fontFace: "Sitka Text" }], " = ", ["argmax ln ", recto], "ℒ(θ)"], x + 2.85, y, wc - 2.85, 17);
      },
      figura: "verosimilitud_sin_bines.png", alt: "Cada posición medida, sin agrupar, y la gaussiana de máxima verosimilitud",
      puntos: [[MAS, "Usa cada posición, sin bines: σ = 43.1 ± 1.7 nm."],
        [MAS, "Gaussiana: μ es el promedio y σ², la varianza."],
        [MAS, "Error, de la curvatura: ", formula],
        [MENOS, "No muestra si el modelo describe los datos."]] },
  ];
  opciones.forEach((o, k) => {
    const x = MX + k * (wc + hueco);
    s.addShape(pres.ShapeType.line, { x, y: y0, w: wc, h: 0, line: { color: C.accent6, width: 0.75 } });
    texto(s, o.n, { x, y: y0 + 0.1, w: 0.4, h: 0.42, fontFace: F.num, fontSize: 22, color: C.text2 });
    texto(s, o.titulo, { x: x + 0.45, y: y0 + 0.12, w: wc - 0.45, h: 0.4, fontFace: THEME.headFontFace, fontSize: 20 });
    texto(s, o.que, { x, y: y0 + 0.6, w: wc, h: 0.3, fontSize: 14 });
    o.formulas(x, y0 + 0.95);
    figura(s, FIG + o.figura, { x, y: y0 + 1.42, w: wc, h: 2.15 }, o.alt);
    const lineas = [];
    o.puntos.forEach(([color, t, mate], n) => {
      const ultimo = n === o.puntos.length - 1;
      lineas.push({ text: color === MAS ? "+" : "−", options: { bold: true, color, paraSpaceAfter: 2 } });
      if (mate) lineas.push({ text: "  " + t }, ...mate.slice(0, -1), { text: mate[mate.length - 1].text, options: Object.assign({ breakLine: !ultimo }, mate[mate.length - 1].options) });
      else lineas.push({ text: "  " + t, options: { breakLine: !ultimo } });
    });
    texto(s, lineas, { x, y: y0 + 3.67, w: wc, h: 0.95, fontSize: 13.5, lineSpacingMultiple: 1.02 });
  });
  s.addNotes("Lo que la diapositiva dice corto: ℒ, la verosimilitud, es la probabilidad de haber medido justo estas posiciones si el modelo tuviera esos parámetros; se eligen los que la hacen máxima. Agrupar pierde información porque dentro de un bin todas las posiciones valen igual. Máxima verosimilitud no muestra si el modelo es bueno: para eso se mira el histograma, que es lo que hace bien la opción 1.\nLas dos figuras usan los mismos datos: las 334 posiciones x de la partícula atrapada en un escalón de 30 s a 4.80 mW (LASER 5, primer escalón, ya sin deriva; tabla verosimilitud_pasos.csv). Se hacen con figuras_presentacion.py: histograma_segun_bines y verosimilitud_sin_bines.\nOpción 1: a cada histograma se le ajusta la gaussiana por cuadrados mínimos, con error raíz de n en cada bin y sin los bines vacíos (lo habitual). Con bines de 50 nm da σ = 44.7 ± 1.8 nm; con bines de 8 nm, 38.3 ± 1.6 nm: ahí hay 15 bines con menos de 5 cuentas, donde raíz de n ya no es un buen error, y el ancho sale chico. Entre 5 y 80 bines el resultado va de 49 a 38 nm. Sin pesos cambia menos (de 49 a 42 nm), pero entonces no hay error en cada punto.\nOpción 2: cada raya de abajo es una posición medida; no se agrupa nada. Para una gaussiana cualquiera, la verosimilitud es el producto de lo que vale la curva en cada raya. Una muy angosta les daría una probabilidad casi nula a las posiciones de los costados; una muy ancha, poca a todas. La que hace máximo el producto, que es la dibujada, tiene σ = 43.1 ± 1.7 nm: el desvío estándar de las posiciones. El error sale de la curvatura de ln ℒ en el máximo (la derivada segunda de la fórmula se evalúa ahí).\nEn la trampa: σ² = kT/κ, así que la rigidez de máxima verosimilitud es la de equipartición, κ = kT/Var(x), sin armar ningún histograma. El histograma queda para mostrar la forma del pozo. Este σ es el que se mide tal cual: para la rigidez se le resta el error de medición y se corrige la exposición de la cámara.\nEl producto supone posiciones independientes. A potencia máxima el tiempo de relajación de la trampa (unos 28 ms) es menor que el tiempo entre cuadros (76 ms) y casi lo son; con la trampa floja las posiciones seguidas se parecen: el valor ajustado no cambia pero el error sale más chico de lo que es. Por eso el ajuste del análisis usa la verosimilitud de la trayectoria entera: browniano en un pozo parabólico (Ornstein–Uhlenbeck) promediado durante la exposición de la cámara, más el error de localización (3 - potencial con barrido de potencias/verosimilitud de la trayectoria.ipynb, sección 4, y codigo/verosimilitud.py). Da la misma κ que equipartición en los 20 tramos.");
}
{
  const s = contenido(S5, "¿Pozo o partícula libre? La trayectoria decide", "controladores");
  const g = figura(s, "3 - potencial con barrido de potencias/cociente_acumulado.png", { x: MX, y: Y0, w: 7.6, h: 4.5 }, "Logaritmo del cociente de verosimilitudes acumulado en el tiempo, a tres potencias",
    "Cuánto más probable es la trayectoria medida con la partícula en el pozo que con la partícula libre, sumado paso a paso. Un escalón de cada potencia.");
  const x = MX + g.w + 0.65, w = W - MX - x;
  secundario(s, "Para cada paso entre dos cuadros se calcula su probabilidad con el pozo ajustado y con difusión libre. La diferencia se acumula.", x, Y0 - 0.05, w, 1.25);
  dato(s, x, Y0 + 1.35, w, "10⁷ a 10⁷⁶", "", "Veces más probable con el pozo que sin él, según la potencia");
  dato(s, x, Y0 + 2.9, w, "68 a 87", "%", "De los pasos, el pozo da el más probable");
  s.addNotes("Fuente: 3 - potencial con barrido de potencias/verosimilitud de la trayectoria.ipynb y resultados/verosimilitud_*.csv (LASER 5 y BARRIDO POTENCIAS 2). La figura es LASER 5, eje x, escalones de «30», «15» y «7» mW del display: 4.80, 1.83 y 0.37 mW reales (el último sale de interpolar la calibración, ± 0.5 mW).\nPaso en el pozo: Ornstein–Uhlenbeck con la rigidez de la parábola ajustada al histograma; paso libre: gaussiana de varianza 2 D Δt, con D de la partícula suelta. Aun dándole al libre el D que más lo favorece, el pozo gana (ln del cociente de 15 a 93). Con la trampa floja la diferencia por paso es chica, porque en un cuadro la partícula todavía no siente el pozo.\nREVISAR si esto entra en la charla o queda como diapositiva de respaldo. Hay más figuras en el notebook (cociente_por_paso, pasos_normalizados, kappa_mv_equiparticion, perfil_exposicion).");
}
{
  const s = contenido(S5, "Lejos del centro: mover la platina de golpe y mirar cómo vuelve", "controladores");
  video(s, "patadas", MX, Y0, VID, "Video en cámara lenta: tres patadas de la platina");
  pasoNumerado(s, COL.x, Y0, COL.w, "1", "La platina corre la muestra unos 6 µm en 0.3 s. El líquido arrastra a la partícula fuera del centro.");
  pasoNumerado(s, COL.x, Y0 + 1.05, COL.w, "2", "La partícula no tiene inercia: en cada instante la fuerza de la trampa iguala al roce.");
  ecuacion(s, ["F = γ (v", ["partícula", { subscript: true }], " − v", ["líquido", { subscript: true }], ")"], COL.x + 0.5, Y0 + 1.95, COL.w - 0.5, 22);
  pasoNumerado(s, COL.x, Y0 + 2.75, COL.w, "3", "Cada par de cuadros da un punto de fuerza contra posición.");
  secundario(s, "La platina se mide en el video, no con el motor. En el video: una patada de la que vuelve y otra con la que se escapa.", COL.x + 0.5, Y0 + 3.6, COL.w - 0.5, 1.0);
  s.addNotes("Video: patadas.mp4 (BARRIDO 1, patadas 2, 12 y 1, en cámara lenta ×0.3). La cruz roja es la trampa; el trazo, la trayectoria medida.\nFuente: 2 - potencial con patadas/RESUMEN.md. Los valores del motor no sirven: el desplazamiento real es en mediana el 5 % del paso pedido.");
}
{
  const s = contenido(S5, "El pozo entero es gaussiano, de 1.18 µm de ancho", "controladores");
  const w = (W - 2 * MX - 0.5) / 2;
  const g1 = figura(s, "2 - potencial con patadas/mapa_de_fuerza.png", { x: MX, y: Y0, w, h: 3.6 }, "Fuerza de la trampa contra la posición de la partícula");
  const g2 = figura(s, "2 - potencial con patadas/pozo_de_potencial.png", { x: MX + w + 0.5, y: Y0, w, h: 3.6 }, "Pozo de potencial reconstruido, con el ajuste gaussiano");
  const y = Math.max(g1.y + g1.h, g2.y + g2.h) + 0.35, wd = (W - 2 * MX - 3 * 0.3) / 4;
  dato(s, MX, y, wd, "1.8 ± 0.2", "pN/µm", "Rigidez en el centro", 26);
  dato(s, MX + (wd + 0.3), y, wd, "1.3 ± 0.1", "pN", "Fuerza máxima", 26);
  dato(s, MX + 2 * (wd + 0.3), y, wd, "1.18 ± 0.07", "µm", "Ancho del pozo", 26);
  dato(s, MX + 3 * (wd + 0.3), y, wd, "610 ± 70", "kBT", "Profundidad", 26);
  s.addNotes("Fuente: 2 - potencial con patadas/RESUMEN.md (a potencia máxima, 4.80 mW reales; 12/11). κ/γ = 36 ± 4 s⁻¹, tiempo de relajación 28 ms. El pozo es gaussiano hasta unos 3 µm; más lejos tiene una cola débil (40 a 100 kT entre 3 y 4.5 µm) que la gaussiana no tiene. Figuras: mapa y pozo cortados en tramos de igual cantidad de intervalos (resultados/pozo_mapa_misma_cantidad.csv y pozo_potencial_misma_cantidad.csv); las barras del pozo no incluyen el error de γ, que es una escala común. La fuerza se anula pasados 3.5 µm; la partícula se escapa con patadas de más de unos 8 µm.");
}
{
  const s = contenido(S5, "Dos métodos, la misma rigidez", "controladores");
  const w = 4.4;
  texto(s, "Temblor térmico", { x: MX, y: Y0, w, h: 0.32, fontFace: F.fuerte, fontSize: 14, color: C.text2 });
  dato(s, MX, Y0 + 0.2, w, "2.0 a 2.1", "pN/µm", "De la varianza de la posición. No hace falta γ.", 44);
  texto(s, "Patadas", { x: MX + w + 0.9, y: Y0, w, h: 0.32, fontFace: F.fuerte, fontSize: 14, color: C.text2 });
  dato(s, MX + w + 0.9, Y0 + 0.2, w, "1.8 ± 0.2", "pN/µm", "De la velocidad con que vuelve. Hace falta γ.", 44);
  principal(s, "Misma muestra y mismo día (12/11), a potencia máxima: 4.80 mW.", MX, Y0 + 2.1, 9.7, 0.45);
  s.addShape(pres.ShapeType.line, { x: MX, y: Y0 + 2.95, w: 9.7, h: 0, line: { color: C.accent6, width: 0.75 } });
  texto(s, "Todavía abierto", { x: MX, y: Y0 + 3.15, w: 6, h: 0.32, fontFace: F.fuerte, fontSize: 14, color: C.text2 });
  const wq = (9.7 - 2 * 0.45) / 3;
  ["El 19/11 la trampa fue 1.3 a 1.7 veces menos rígida que el 12/11 a igual potencia.",
    "La difusión medida corresponde a ~25 % de glicerina, no a la receta anotada.",
    "La exposición de la cámara del 12/11 no se anotó, y cambia la rigidez a potencia alta."].forEach((q, i) => {
    secundario(s, q, MX + i * (wq + 0.45), Y0 + 3.6, wq, 1.3);
  });
  s.addNotes("Fuente: RESUMEN.md de los objetivos 2 y 3 y «Preguntas abiertas» del README. Barrido de potencias a 4.8 mW el 12/11: 2.03 ± 0.33 y 2.11 ± 0.73 pN/µm; el 19/11: 1.0 a 1.5 pN/µm.\nCOMPLETAR cuando termine el análisis.");
}

// ================================================================== Cierre
pres.addSection({ title: S6 });
{
  const s = contenido(S6, "Conclusiones", "tapa_final");
  const fila = (y, valor, unidad, t) => {
    texto(s, [{ text: valor, options: { fontFace: F.num, fontSize: 30 } }, { text: unidad ? " " + unidad : "", options: { fontFace: F.chico, fontSize: 14, color: C.text2 } }], { x: MX, y, w: 4.2, h: 0.8, valign: "middle" });
    texto(s, t, { x: MX + 4.5, y, w: 6.2, h: 0.8, fontSize: 15, valign: "middle" });
  };
  fila(Y0, "16 a 47", "nm", "El análisis de imagen ubica el centro de cada partícula muy por debajo del píxel.");
  fila(Y0 + 1.15, "0.08 a 0.09", "µm²/s", "Las microesferas libres hacen un movimiento browniano: desplazamiento cuadrático medio lineal y pasos gaussianos.");
  fila(Y0 + 2.3, "≈ 2", "pN/µm", "La trampa es un pozo gaussiano. Dos métodos independientes dan la misma rigidez a potencia máxima.");
  fila(Y0 + 3.45, "0.23", "pN/µm por mW", "La rigidez es proporcional a la potencia del láser.");
  s.addNotes("BOCETO: reescribir cuando termine el análisis. En curso: la diferencia de rigidez entre los dos días y la composición de la muestra.");
}
{
  const s = nueva("Foto", S6, "Gracias");
  s.background = { path: path.join(REC, "tapas", "final.jpg") };
  papel(s, MX, 0.65, 4.6, 2.75);
  s.addText("Gracias", { placeholder: "title" });
  s.addText("¿Preguntas?", { placeholder: "bajada" });
  s.addText(" ", { placeholder: "autores" });
  s.addNotes("La misma grabación de la portada, ahora entera (241 s). A los 174 s la partícula deja de estar en la trampa: la línea oscura es su camino desde ahí, y el anillo rojo, donde estaba el láser.");
}

(async () => {
  if (SOLO && elegidas === 0) throw new Error(`SOLO="${SOLO}": ninguna diapositiva tiene eso en el título`);
  await pres.writeFile({ fileName: SALIDA });
  if (process.env.APLICAR_TEMA) {
    const { applyTheme } = require(process.env.APLICAR_TEMA);
    await applyTheme(SALIDA, THEME);
  }
  console.log("escrito", SALIDA, (fs.statSync(SALIDA).size / 1e6).toFixed(1), "MB");
})();
