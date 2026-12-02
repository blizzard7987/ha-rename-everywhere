// Render the brand images Home Assistant shows for the integration, and the mark
// in the header of the page.
//
// Source: brand/icon.svg. The dark variant only differs in the colour of the cursor.
// Run with `npm run brand` in the frontend folder.

import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

import { Resvg } from "@resvg/resvg-js";

const CURSOR_ON_LIGHT = "#1F2937";
const CURSOR_ON_DARK = "#F1F5F9";

const root = join(dirname(fileURLToPath(import.meta.url)), "..", "..");
const target = join(root, "custom_components", "rename_everywhere", "brand");
const light = readFileSync(join(root, "brand", "icon.svg"), "utf8");
const dark = light.replaceAll(CURSOR_ON_LIGHT, CURSOR_ON_DARK);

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

// The same shapes for the header of the page. There the cursor takes the colour of
// the text around it, so one version serves every theme.
const shapes = light
  .replace(/<!--[\s\S]*?-->/g, "")
  .replace(/<svg[^>]*>|<\/svg>/g, "")
  .replaceAll(CURSOR_ON_LIGHT, "currentColor")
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
