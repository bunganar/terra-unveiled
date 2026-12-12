// Copy the MapLibre worker files next to the bundle (public/maplibre/), so maps render without reaching unpkg.
// Run before rendering: render_folder.mjs imports it; for Studio or `npx remotion render`, run `node ensure_static.mjs`.
import fs from "node:fs";
const dir = "public/maplibre";
fs.mkdirSync(dir, { recursive: true });
for (const f of ["maplibre-gl-worker.mjs", "maplibre-gl-shared.mjs"]) {
  fs.copyFileSync(`node_modules/maplibre-gl/dist/${f}`, `${dir}/${f}`);
}
