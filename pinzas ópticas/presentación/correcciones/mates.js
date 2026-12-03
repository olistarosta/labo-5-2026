// Renderiza ecuaciones en LaTeX con MathJax, sin navegador y sin tener LaTeX instalado.
//
//   bun mates.js <entrada.json> <salida.json> [carpeta de PNG] [px por em]
//
// entrada:  [{ "id": "...", "tex": "...", "bloque": true | false }, ...]
// salida:   { id: { svg, ancho, alto, bajo } }   medidas en em (1 em = el cuerpo de la letra); «bajo» es cuánto baja de
//           la línea de base. El SVG usa currentColor: toma el color del texto que lo rodea.
// Con carpeta de PNG escribe además <id>.png y <id>.svg con el color de la tinta de la presentación, para el pptx.
//
// Necesita los paquetes mathjax-full y @resvg/resvg-js. No se instalan en el repositorio: la variable MODULOS dice
// dónde están (una carpeta con node_modules; ver LEEME.md, «Correcciones»).
const fs = require("fs");
const path = require("path");
const modulos = process.env.MODULOS || path.join(__dirname, "node_modules");
const de = (m) => require(path.join(modulos, m));

const { mathjax } = de("mathjax-full/js/mathjax.js");
const { TeX } = de("mathjax-full/js/input/tex.js");
const { SVG } = de("mathjax-full/js/output/svg.js");
const { liteAdaptor } = de("mathjax-full/js/adaptors/liteAdaptor.js");
const { RegisterHTMLHandler } = de("mathjax-full/js/handlers/html.js");
const { AllPackages } = de("mathjax-full/js/input/tex/AllPackages.js");

const TINTA = "#1C222B";
const [entrada, salida, carpeta, pxPorEm] = process.argv.slice(2);
const pedidos = JSON.parse(fs.readFileSync(entrada, "utf8"));

const adaptor = liteAdaptor();
RegisterHTMLHandler(adaptor);
const documento = mathjax.document("", {
  InputJax: new TeX({ packages: AllPackages.filter((p) => p !== "bussproofs") }),
  OutputJax: new SVG({ fontCache: "none" }),
});

const resultado = {};
for (const p of pedidos) {
  const nodo = documento.convert(p.tex, { display: !!p.bloque, em: 16, ex: 8, containerWidth: 1600 });
  let svg = adaptor.innerHTML(nodo);
  if (/data-mjx-error|merror/.test(svg)) throw new Error("LaTeX con error en «" + p.id + "»: " + p.tex);
  const caja = /viewBox="([-\d.]+) ([-\d.]+) ([-\d.]+) ([-\d.]+)"/.exec(svg).slice(1).map(Number);
  const ancho = caja[2] / 1000, alto = caja[3] / 1000, bajo = (caja[1] + caja[3]) / 1000;
  svg = svg.replace(/ style="[^"]*"/, "").replace(/ width="[^"]*"/, "").replace(/ height="[^"]*"/, "").replace(/ role="img"/, "").replace(/ focusable="false"/, "");
  resultado[p.id] = { svg, ancho, alto, bajo };
  if (carpeta) {
    const k = Number(pxPorEm || 100);
    const suelto = svg.replace("<svg ", `<svg width="${(ancho * k).toFixed(2)}" height="${(alto * k).toFixed(2)}" `).replace(/currentColor/g, TINTA);
    fs.mkdirSync(carpeta, { recursive: true });
    fs.writeFileSync(path.join(carpeta, p.id + ".svg"), suelto);
    const { Resvg } = de("@resvg/resvg-js");
    fs.writeFileSync(path.join(carpeta, p.id + ".png"), new Resvg(suelto, { fitTo: { mode: "width", value: Math.max(2, Math.round(ancho * k)) } }).render().asPng());
  }
}
fs.writeFileSync(salida, JSON.stringify(resultado));
console.log(Object.keys(resultado).length + " ecuaciones");
