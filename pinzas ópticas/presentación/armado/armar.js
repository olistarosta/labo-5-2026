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
// (preparación, el kit, la computadora, el pizarrón).
//   - Donde la escena importa va NÍTIDA y a pantalla completa: portada y separadores (con el título en
//     una tarjeta), y las diapositivas del equipo (montaje con el láser apagado, vidrios, muestra, y
//     la radiografía con el camino del láser), con rótulos sobre la imagen.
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
function video(s, nombre, x, y, w, alt) {
  const tapa = fs.readFileSync(path.join(REC, "portadas de video", nombre + ".jpg")).toString("base64");
  s.addMedia({ type: "video", path: path.join(CLIPS, nombre + ".mp4"), cover: "image/jpeg;base64," + tapa, x, y, w, h: w * 0.8, altText: alt });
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
  const s = pres.addSlide({ masterName: "Contenido", sectionTitle: sec });
  s.background = { path: path.join(LAB, `lab_${vista}_fondo.jpg`) };
  s.addText(sec.replace(/^(\d\d) /, "$1   "), { placeholder: "seccion" });
  s.addText(titulo, { placeholder: "title" });
  return s;
}
function seccion(sec, titulo, bajada, vista) {
  const s = pres.addSlide({ masterName: "Sección", sectionTitle: sec });
  s.background = { path: path.join(LAB, `lab_${vista}.jpg`) };
  papel(s, MX, 2.25, 5.4, 3.45);
  s.addText(sec.slice(0, 2), { placeholder: "numero" });
  s.addText(titulo, { placeholder: "title" });
  s.addText(bajada, { placeholder: "bajada" });
  return s;
}
// el render nítido a pantalla completa, con rótulos sobre la imagen: [texto, x e y del rótulo, x e y del punto] en pulgadas
function nitida(sec, titulo, vista, rotulos) {
  const s = pres.addSlide({ masterName: "Contenido", sectionTitle: sec });
  s.background = { path: path.join(LAB, `lab_${vista}.jpg`) };
  // una placa clara detrás del título, porque acá la imagen va nítida y puede haber algo oscuro debajo
  papel(s, MX - 0.25, 0.36, titulo.length * 0.185 + 0.75, 1.32);
  s.addText(sec.replace(/^(\d\d) /, "$1   "), { placeholder: "seccion" });
  s.addText(titulo, { placeholder: "title" });
  for (const [t, tx, ty, px, py, lado] of rotulos) {
    const w = t.length * 0.088 + 0.24, h = 0.3;
    const derecha = lado !== "izq"; // el texto queda a la derecha de su ancla (tx, ty) o a la izquierda
    s.addShape(pres.ShapeType.line, { x: Math.min(tx, px), y: Math.min(ty, py), w: Math.abs(px - tx), h: Math.abs(py - ty), flipH: px < tx, flipV: py < ty, line: { color: C.text1, width: 0.75 } });
    s.addShape(pres.ShapeType.ellipse, { x: px - 0.04, y: py - 0.04, w: 0.08, h: 0.08, fill: { color: C.text1 }, line: { color: C.background2, width: 0.75 } });
    s.addText(t, { x: derecha ? tx : tx - w, y: ty - h / 2, w, h, margin: 0, shape: pres.ShapeType.rect, fill: { color: C.background2, transparency: 6 }, line: { color: C.accent6, width: 0.5 },
      fontSize: 11.5, fontFace: F.chico, color: C.text1, align: "center", valign: "middle" });
  }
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
  const s = pres.addSlide({ masterName: "Foto", sectionTitle: S0 });
  s.background = { path: path.join(LAB, "lab_general.jpg") };
  papel(s, MX, 0.65, 6.3, 3.95);
  s.addText("Pinzas ópticas", { placeholder: "title" });
  s.addText("Movimiento browniano de microesferas y caracterización de una trampa óptica", { placeholder: "bajada" });
  s.addText([
    { text: "Integrantes: completar", options: { breakLine: true } },
    { text: "Laboratorio 5  ·  Departamento de Física, FCEN, UBA  ·  2026" },
  ], { placeholder: "autores" });
  s.addNotes("COMPLETAR: integrantes, docentes y fecha.\nEl fondo de toda la presentación es el laboratorio, modelado en Blender (presentación/armado/laboratorio_blender.py): la mesada con el pizarrón, la heladerita con las muestras, la estación de preparación con el sonicador, el kit de pinzas ópticas y la computadora. Cada sección abre con la vista de su estación. En la versión HTML la cámara puede viajar de una estación a la otra.");
}

// ================================================================== 01 Desarrollo experimental
pres.addSection({ title: S1 });
seccion(S1, "Desarrollo experimental", "El equipo, los vidrios y la muestra.", "kit_lejos")
  .addNotes("Vista: el kit sobre su mesa óptica.");
const ROTULOS_KIT = JSON.parse(fs.readFileSync(path.join(__dirname, "rotulos_kit.json"), "utf8"));
nitida(S1, "El montaje", "kit", ROTULOS_KIT.kit)
  .addNotes("Render del kit Thorlabs EDU-OT3, modelado con las fotos y la lista de componentes de Thorlabs. Con el láser apagado es un microscopio: un LED ilumina la muestra desde abajo, el objetivo de 63× (NA 0.8, sin aceite) y la lente de tubo forman la imagen en la cámara, y la platina mueve la muestra en X e Y con motores (Z es a mano). El brazo del láser se presenta en la sección 04.\nLos rótulos son cuadros de texto y líneas: se pueden mover.\nCOMPLETAR: si hay una foto real del montaje, puede ir acá o en una diapositiva aparte.\nREVISAR contra el equipo del laboratorio: versión del kit, cámara y controladores.");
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
  const s = nitida(S1, "La muestra", "muestra", ROTULOS_KIT.muestra);
  const x = 9.3, w = 3.55;
  papel(s, x, 0.36, w, 2.5);
  texto(s, "Una gota de la suspensión, entre el portaobjetos y el cubreobjetos.", { x: x + 0.28, y: 0.54, w: w - 0.56, h: 0.75, fontSize: 13.5 });
  dato(s, x + 0.28, 1.3, 1.4, "27", "µl", "Volumen de la gota", 24);
  dato(s, x + 1.95, 1.3, 1.5, "≈ 3", "µm", "Diámetro nominal de las microesferas", 24);
  s.addNotes("Render: el portaobjetos con la gota bajo el cubreobjetos, apoyado en el brazo de la platina, entre el LED (abajo) y el objetivo (arriba). El objetivo trabaja a 0.3 mm de la muestra.\nFuente: docs/cuaderno_de_laboratorio.md («usamos 27 µl»; BROWNIANO 1 fue con otra muestra, 30 µl).\nCOMPLETAR / REVISAR: tamaño nominal de las microesferas y proporción de glicerina de la muestra. La receta anotada (60 ml de agua y 65 ml de glicerina) no coincide con la difusión medida, que corresponde a ~25 % de glicerina; por eso no puse la proporción.");
}
{
  const s = contenido(S1, "Lo que ve la cámara", "kit_lejos");
  s.addImage({ path: path.join(REC, "portadas de video", "campo.png"), x: MX, y: Y0, w: 5.5, h: 4.4, altText: "Campo completo del microscopio, en grises" });
  pie(s, "Un cuadro completo de la cámara (BROWNIANO 2), canal verde en grises.", MX, Y0 + 4.52, 5.5);
  const x = MX + 5.5 + 0.75, w = W - MX - x;
  principal(s, "El LED ilumina la muestra desde abajo. El objetivo y la lente de tubo forman la imagen en la cámara: cada microesfera es un anillo oscuro de unos 35 píxeles.", x, Y0 - 0.05, w, 1.35);
  dato(s, x, Y0 + 1.5, 2.6, "94.61", "nm/px", "Escala, medida con una retícula de 0.01 mm");
  dato(s, x + 3.0, Y0 + 1.5, 2.7, "121 × 97", "µm", "Campo de la cámara");
  dato(s, x, Y0 + 3.05, 2.6, "10 a 14", "cuadros/s", "Según la grabación");
  s.addNotes("Fuentes: 0 - calibración y precisión/RESUMEN.md (escala 94.61 ± 0.04 nm/px, campo 121 × 97 µm, cuadros por segundo 10.02 / 12.50 / 13.13 / 13.75).");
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
  s.addNotes(NOTA_ANALISIS + "\nLos dos primeros videos amplían la misma partícula (la 22, la del recuadro del tercer video): es la que está mejor en foco. Se mueve menos que las otras (paso de 1.3 px por cuadro contra 2.1 a 2.5, y casi sin deriva), así que probablemente esté cerca del vidrio.\nRealce: diferencia de gaussianas sobre la imagen invertida (anchos 0.6 R y 1.5 R, con R = 17 px, el radio de la partícula en la imagen, que es un parámetro de la conversión): lo que mide como una partícula sobrevive, el grano fino y el fondo se cancelan. El resultado se lee en veces el ruido. Sirve para encontrar las partículas, no para medirlas: el suavizado borra el borde.\nDetección: máximos locales del realce por encima de 12 veces el ruido, a más de 2 R uno de otro. De acá no sale ningún radio: la conversión usa siempre R = 17 px.");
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
seccion(S3, "Movimiento browniano", "Sin láser, la partícula camina al azar.", "pizarron")
  .addNotes("Vista: el pizarrón, con la física de la charla en tiza.");
{
  const s = contenido(S3, "Sin láser, la partícula camina al azar", "pizarron");
  const g = figura(s, "1 - movimiento browniano/trayectorias_libres.png", { x: MX, y: Y0 - 0.1, w: 6.2, h: 4.75 }, "Trayectorias de seis microesferas libres, cada una en su casilla y de un color",
    "");
  const x = MX + g.w + 0.6, w = W - MX - x;
  principal(s, "El líquido la empuja todo el tiempo y en todas las direcciones. Cada paso es independiente del anterior.", x, Y0, w, 1.0);
  secundario(s, "Seis microesferas libres durante unos 5 s, a la misma escala y sin la deriva del líquido. El punto negro es dónde empezó cada una.", x, Y0 + 1.15, w, 0.9);
  ecuacion(s, ["⟨Δr²(τ)⟩ = 4 D τ"], x, Y0 + 2.35, w, 28);
  secundario(s, "El desplazamiento cuadrático medio crece en línea recta con el retardo τ. La pendiente da el coeficiente de difusión D.", x, Y0 + 3.1, w, 1.0);
  s.addNotes("Figura: presentación/armado/figuras_presentacion.py, trayectorias_libres. Seis partículas libres de tamaño nominal: las tres trayectorias más largas de BROWNIANO 2 (arriba) y las tres más largas de LASER 5 (abajo, lejos del láser), las dos del 12/11. El color no significa nada: es para distinguirlas. De cada una, el primer tramo de 60 cuadros seguidos (6 s en BROWNIANO 2, 4.6 s en LASER 5), sin su deriva (una recta ajustada a toda su trayectoria). Cada casilla mide 2.2 µm.");
}
{
  const s = contenido(S3, "El desplazamiento cuadrático medio crece en línea recta", "pizarron");
  const g = figura(s, "1 - movimiento browniano/msd_promedio.png", { x: MX, y: Y0, w: 7.6, h: 4.5 }, "Desplazamiento cuadrático medio contra el retardo para partículas nominales, intermedias y chicas, con sus ajustes lineales",
    "Desplazamiento cuadrático medio promedio de las partículas libres del 12/11, por tamaño aparente. Las rectas son ajustes lineales.");
  const x = MX + g.w + 0.65, w = W - MX - x;
  dato(s, x, Y0 - 0.05, w, "0.97 a 1.02", "", "Pendiente en escala log-log. Un browniano da 1");
  dato(s, x, Y0 + 1.5, w, "0.076 ± 0.003", "µm²/s", "D de las partículas nominales (12/11)");
  dato(s, x, Y0 + 3.05, w, "0.26 ± 0.02", "µm²/s", "D de las chicas: más de tres veces más rápido");
  s.addNotes("Fuente: 1 - movimiento browniano/RESUMEN.md y figuras/todas las grabaciones/. 102 trayectorias nominales el 12/11; el 19/11 dan 0.091 ± 0.004 µm²/s (hay figura msd_promedio_19-11).\nLas rectas de la figura son un ajuste lineal pesado a los puntos dibujados (figuras_presentacion.py).");
}
{
  const s = contenido(S3, "Los pasos son gaussianos e independientes", "pizarron");
  const g = figura(s, "1 - movimiento browniano/histograma_pasos.png", { x: MX, y: Y0, w: 7.6, h: 4.5 }, "Histograma de los desplazamientos entre cuadros, con una gaussiana",
    "Histograma de los pasos entre cuadros de la muestra del 12/11, cada paso dividido por el desvío de su partícula.");
  const x = MX + g.w + 0.65, w = W - MX - x;
  dato(s, x, Y0 - 0.05, w, "254", "trayectorias", "Partículas libres, de 14 grabaciones");
  dato(s, x, Y0 + 1.5, w, "1.00 ± 0.02", "", "Dy / Dx: difunden igual en las dos direcciones");
  dato(s, x, Y0 + 3.05, w, "+0.002", "", "Correlación entre partículas: no se mueven juntas");
  s.addNotes("Fuente: 1 - movimiento browniano/RESUMEN.md y resultados/todas_histograma_pasos.csv. El histograma tiene algo más de cola que una gaussiana (curtosis 0.35 a 0.5); en trozos de 6 s es gaussiano.");
}
{
  const s = contenido(S3, "De la difusión sale el arrastre, la vara para medir fuerzas", "pizarron");
  const g = figura(s, "1 - movimiento browniano/D_vs_radio.png", { x: MX, y: Y0, w: 7.3, h: 4.5 }, "Coeficiente de difusión contra el radio aparente de las partículas",
    "Coeficiente de difusión contra el radio aparente. Las partículas más chicas difunden más rápido.");
  const x = MX + g.w + 0.65, w = W - MX - x;
  ecuacion(s, ["D = k", ["B", { subscript: true }], "T / γ"], x, Y0 - 0.05, w, 26);
  secundario(s, "La misma fricción que frena a la partícula fija cuánto difunde. Para una esfera, γ = 6πηR.", x, Y0 + 0.65, w, 0.9);
  dato(s, x, Y0 + 1.75, w, "5.0 ± 0.2", "× 10⁻⁸ N·s/m", "Arrastre γ de las partículas nominales");
  principal(s, "Con γ medido, una velocidad se convierte en una fuerza.", x, Y0 + 3.3, w, 0.9);
  s.addNotes("Fuente: RESUMEN.md de los objetivos 1 y 2 (γ = (5.0 ± 0.2) × 10⁻⁸ N·s/m, de las libres de la misma muestra). Viscosidad efectiva 1.6 a 1.9 mPa·s.");
}

// ================================================================== 04 La pinza
pres.addSection({ title: S4 });
seccion(S4, "La pinza óptica", "Se prende el láser.", "kit_encendido")
  .addNotes("Vista: el kit con el haz prendido. En el aire el haz no se vería así; está dibujado para que se entienda el camino.");
{
  const s = nitida(S4, "El camino del láser", "radiografia", ROTULOS_KIT.radiografia);
  const x = 8.35, w = 4.5;
  papel(s, x, 0.36, w, 2.42);
  texto(s, [
    { text: "Rojo: el láser", options: { fontFace: F.fuerte, color: C.accent1, breakLine: true } },
    { text: "Dibujado exagerado, para ver qué hace cada pieza: las lentes le cambian el ancho y cada espejo le saca un poco de luz. «30 mW» en el controlador son 4.80 mW medidos.", options: { breakLine: true } },
    { text: "Amarillo: la luz del LED", options: { fontFace: F.fuerte, color: "9A7400", breakLine: true } },
    { text: "Atraviesa el dicroico y forma la imagen en la cámara. El mismo objetivo enfoca el láser y mira la muestra." },
  ], { x: x + 0.25, y: 0.52, w: w - 0.5, h: 2.1, fontSize: 11.5, fontFace: F.chico, lineSpacingMultiple: 1.18 });
  s.addNotes("El kit entero con las carcasas transparentes (la «radiografía») y el láser prendido. El haz sale fino del diodo; la lente de 20 mm lo enfoca en un punto (ahí brilla más); se abre hasta la de 100 mm, que lo colima cinco veces más ancho y más tenue; los dos espejos a 45° lo suben; la placa dicroica, dentro del cubo, lo refleja hacia abajo y el objetivo lo concentra en la muestra. La luz blanca del LED hace el camino inverso: atraviesa el dicroico y la lente de tubo forma la imagen en la cámara; un filtro corta el láser que vuelve.\nLos haces están dibujados: en el aire no se verían. El ancho sigue a las lentes (f = 20 y 100 mm: ×5); la pérdida en cada espejo es inventada, para que se note.\nDiodo L658P040 (658 nm, 40 mW), dicroico pasa-cortos de 605 nm, filtro de 650 nm delante de la cámara.\nCalibración de potencia del 19/11: 30 → 4.80, 25 → 4.27, 20 → 3.15, 15 → 1.83, 5 → 0.0044 mW. COMPLETAR dónde se midió.");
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
  s.addNotes("Esquema propio (presentación/armado/esquemas.py); los rótulos son cuadros de texto. El pozo dibujado es gaussiano con el ancho que se midió (1.14 µm); la línea punteada es la parábola del centro.");
}
{
  const s = contenido(S4, "Con el láser prendido, la partícula queda en el foco", "kit_encendido");
  video(s, "atrapada", MX, Y0, VID, "Video: microesfera atrapada bajo el láser");
  const lado = 2.45, x2 = COL.x + lado + 0.45;
  ventanaCon(s, "libre_4", COL.x, Y0, lado, "Libre", "140 s sin láser");
  ventanaCon(s, "trampa_4.85mW", x2, Y0, lado, "Atrapada", "60 s a 4.85 mW");
  principal(s, "Dos trayectorias medidas, a la misma escala. En la trampa la posición se dispersa unos 60 nm: 25 veces menos que el radio de la partícula.", COL.x, Y0 + lado + 0.9, COL.w, 1.2);
  s.addNotes("Video: atrapada.mp4 (BARRIDO POTENCIAS 8, primer minuto, ×4). El punto rojo es la luz del láser que dispersa la partícula.\nVentanas de 9 µm de lado (barra: 2 µm; círculo: contorno de la partícula, radio 1.5 µm). Libre: partícula 1 de BROWNIANO 2 con la deriva restada. Atrapada: desvío de 62 nm en x, que incluye el error de medición (19 a 39 nm).");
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
  s.addNotes("Video: barrido de potencia.mp4 (BARRIDO POTENCIAS 8 entero, ×15). Al apagar el láser, la partícula se va.\nLas tres ventanas: posiciones medidas en cada escalón (misma escala, 9 µm). σ es el desvío de x tal cual se mide; para la rigidez se le resta el error de medición y se corrige el promedio de la cámara durante la exposición (30.5 ms).\nFuente: 3 - potencial con barrido de potencias/RESUMEN.md.");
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
  const s = contenido(S5, "El pozo entero es gaussiano, de 1.14 µm de ancho", "controladores");
  const w = (W - 2 * MX - 0.5) / 2;
  const g1 = figura(s, "2 - potencial con patadas/mapa_de_fuerza.png", { x: MX, y: Y0, w, h: 3.6 }, "Fuerza de la trampa contra la posición de la partícula");
  const g2 = figura(s, "2 - potencial con patadas/pozo_de_potencial.png", { x: MX + w + 0.5, y: Y0, w, h: 3.6 }, "Pozo de potencial reconstruido, con el ajuste gaussiano");
  const y = Math.max(g1.y + g1.h, g2.y + g2.h) + 0.35, wd = (W - 2 * MX - 3 * 0.3) / 4;
  dato(s, MX, y, wd, "1.9 ± 0.2", "pN/µm", "Rigidez en el centro", 26);
  dato(s, MX + (wd + 0.3), y, wd, "1.3 ± 0.1", "pN", "Fuerza máxima", 26);
  dato(s, MX + 2 * (wd + 0.3), y, wd, "1.14 ± 0.09", "µm", "Ancho del pozo", 26);
  dato(s, MX + 3 * (wd + 0.3), y, wd, "600 ± 80", "kBT", "Profundidad", 26);
  s.addNotes("Fuente: 2 - potencial con patadas/RESUMEN.md (a potencia máxima, 4.80 mW reales; 12/11). κ/γ = 38 ± 4 s⁻¹, tiempo de relajación 26 ms. La fuerza se anula pasados 3.5 µm; la partícula se escapa con patadas de más de unos 8 µm.");
}
{
  const s = contenido(S5, "Dos métodos, la misma rigidez", "controladores");
  const w = 4.4;
  texto(s, "Temblor térmico", { x: MX, y: Y0, w, h: 0.32, fontFace: F.fuerte, fontSize: 14, color: C.text2 });
  dato(s, MX, Y0 + 0.2, w, "2.0 a 2.1", "pN/µm", "De la varianza de la posición. No hace falta γ.", 44);
  texto(s, "Patadas", { x: MX + w + 0.9, y: Y0, w, h: 0.32, fontFace: F.fuerte, fontSize: 14, color: C.text2 });
  dato(s, MX + w + 0.9, Y0 + 0.2, w, "1.9 ± 0.2", "pN/µm", "De la velocidad con que vuelve. Hace falta γ.", 44);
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
  const s = contenido(S6, "Conclusiones", "cierre");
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
  const s = pres.addSlide({ masterName: "Foto", sectionTitle: S6 });
  s.background = { path: path.join(LAB, "lab_cierre.jpg") };
  papel(s, MX, 0.65, 4.6, 2.75);
  s.addText("Gracias", { placeholder: "title" });
  s.addText("¿Preguntas?", { placeholder: "bajada" });
  s.addText(" ", { placeholder: "autores" });
  s.addNotes("Vista: la mesada desde el otro lado, con la computadora en foco.");
}

(async () => {
  await pres.writeFile({ fileName: SALIDA });
  if (process.env.APLICAR_TEMA) {
    const { applyTheme } = require(process.env.APLICAR_TEMA);
    await applyTheme(SALIDA, THEME);
  }
  console.log("escrito", SALIDA, (fs.statSync(SALIDA).size / 1e6).toFixed(1), "MB");
})();
