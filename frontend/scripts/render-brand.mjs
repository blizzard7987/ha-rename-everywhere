// Render the brand images Home Assistant shows for the integration, and the mark
// in the header of the page.
//
// Source: brand/icon.svg, drawn for a light ground. On a dark ground the same colours
// fall apart: the stem would be invisible, and the fading dots of the leg would fade
// into the ground instead of standing out. The dark variant therefore swaps colours:
// a light stem that does not outshine the green, a brighter green, and dots that stay
// bright.
// Run with `npm run brand` in the frontend folder.

import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

import { Resvg } from "@resvg/resvg-js";

const STEM = "#1F2937";
export const DARK = {
  [STEM]: "#D5DBE3",
  "#10B981": "#34D399",
  "#3CC89B": "#2FC08A",
  "#7ADBBC": "#2AAC7C",
};

export function darkVariant(svg) {
  return Object.entries(DARK).reduce((text, [from, to]) => text.replaceAll(from, to), svg);
}

const root = join(dirname(fileURLToPath(import.meta.url)), "..", "..");

function main() {
  const target = join(root, "custom_components", "rename_everywhere", "brand");
  const light = readFileSync(join(root, "brand", "icon.svg"), "utf8");
  const dark = darkVariant(light);

  mkdirSync(target, { recursive: true });
  for (const [name, svg, size] of [
    ["icon.png", light, 256],
    ["icon@2x.png", light, 512],
    ["dark_icon.png", dark, 256],
    ["dark_icon@2x.png", dark, 512],
  ]) {
    const png = new Resvg(svg, { fitTo: { mode: "width", value: size } }).render().asPng();
    writeFileSync(join(target, name), png);
    console.log(`${name}  ${size}x${size}  ${png.length} bytes`);
  }

  // The same shapes for the header of the page. There the stem takes the colour of
  // the text around it, so one version serves every theme.
  const shapes = light
    .replace(/<!--[\s\S]*?-->/g, "")
    .replace(/<svg[^>]*>|<\/svg>/g, "")
    .replaceAll(STEM, "currentColor")
    .replace(/\s*\n\s*/g, "")
    .trim();
  const module = [
    "// Generated from brand/icon.svg by `npm run brand`. Do not edit.",
    "export const MARK_SHAPES =",
    `  ${JSON.stringify(shapes)};`,
    "",
  ].join("\n");
  writeFileSync(join(root, "frontend", "src", "mark.ts"), module);
  console.log("frontend/src/mark.ts");
}

if (process.argv[1] === fileURLToPath(import.meta.url)) main();
