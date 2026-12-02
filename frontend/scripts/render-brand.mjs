// Render the brand images Home Assistant shows for the integration.
//
// Source: brand/icon.svg. The dark variant only differs in the colour of the cursor.
// Run with `npm run brand` in the frontend folder.

import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

import { Resvg } from "@resvg/resvg-js";

const root = join(dirname(fileURLToPath(import.meta.url)), "..", "..");
const target = join(root, "custom_components", "rename_everywhere", "brand");
const light = readFileSync(join(root, "brand", "icon.svg"), "utf8");
const dark = light.replaceAll("#1F2937", "#F1F5F9");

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
