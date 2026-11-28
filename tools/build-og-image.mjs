/* Genera la imagen Open Graph del sitio (1200×630) en la raíz del proyecto.
   Uso: node tools/build-og-image.mjs
   Requiere: sharp (npm install). Produce og-image.png, referenciada por
   site_builder.py en og:image y twitter:image. */

import sharp from "sharp";
import { writeFileSync } from "node:fs";
import { join } from "node:path";

const ROOT = process.cwd();
const OUT = join(ROOT, "og-image.png");
const LOGO = join(ROOT, "assets", "brand", "logos", "logo-blanco-800.png");

// Paleta de marca (misma del brand book).
const C = {
  navy: "#0D1B2A",
  navyMid: "#1B3A57",
  gold: "#C5A572",
  ivory: "#F5F1E8",
};
const SERIF = "Georgia, 'Times New Roman', serif";
const SANS = "Arial, Helvetica, sans-serif";

const W = 1200;
const H = 630;

const card = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
  <defs>
    <radialGradient id="glow" cx="50%" cy="0%" r="85%">
      <stop offset="0%" stop-color="${C.navyMid}" stop-opacity="0.75"/>
      <stop offset="60%" stop-color="${C.navy}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="rule" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="${C.gold}"/>
      <stop offset="100%" stop-color="${C.gold}" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <rect width="${W}" height="${H}" fill="${C.navy}"/>
  <rect width="${W}" height="${H}" fill="url(#glow)"/>
  <rect x="32" y="32" width="${W - 64}" height="${H - 64}" fill="none" stroke="${C.gold}" stroke-opacity="0.28" stroke-width="1.5"/>

  <text x="1110" y="104" text-anchor="end" font-family="${SANS}" font-size="17" letter-spacing="4.2" fill="${C.ivory}" fill-opacity="0.55">IDONEIDAD NO. 25795</text>

  <text x="90" y="330" font-family="${SERIF}" font-size="72" fill="${C.ivory}">Estrategia legal</text>
  <text x="90" y="412" font-family="${SERIF}" font-size="72" fill="${C.ivory}">antes de la demanda.</text>

  <rect x="90" y="442" width="150" height="2.5" fill="${C.gold}"/>

  <text x="90" y="486" font-family="${SANS}" font-size="21" letter-spacing="0.4" fill="${C.ivory}" fill-opacity="0.74">Civiles · Corporativos · Patrimoniales · Inmuebles · Migratorios</text>
  <text x="90" y="520" font-family="${SANS}" font-size="21" letter-spacing="0.4" fill="${C.ivory}" fill-opacity="0.74">Familia · Laborales · Propiedad horizontal</text>

  <rect x="90" y="548" width="1020" height="1" fill="url(#rule)" fill-opacity="0.55"/>
  <text x="90" y="578" font-family="${SANS}" font-size="19" letter-spacing="1.6" fill="${C.gold}">+507 6255-7583</text>
  <text x="1110" y="578" text-anchor="end" font-family="${SANS}" font-size="19" letter-spacing="1.6" fill="${C.ivory}" fill-opacity="0.55">Ciudad de Panamá</text>
</svg>`;

// density 72 = 1 px por unidad del viewBox, es decir 1200×630 reales.
const base = await sharp(Buffer.from(card), { density: 72 }).png().toBuffer();

// Logotipo en blanco sobre el fondo navy, arriba a la izquierda. Se recorta la
// transparencia para que el contenido visible alinee con el margen del titular.
const logo = await sharp(LOGO).trim({ threshold: 1 }).resize({ width: 420 }).png().toBuffer();
const logoMeta = await sharp(logo).metadata();

const png = await sharp(base)
  .composite([{ input: logo, top: 56, left: 90, blend: "over" }])
  .png({ compressionLevel: 9 })
  .toBuffer();

writeFileSync(OUT, png);
const meta = await sharp(png).metadata();
console.log(`og-image.png generada: ${meta.width}×${meta.height}, ${(png.length / 1024).toFixed(1)} KB (logo ${logoMeta.width}×${logoMeta.height})`);
