// Render every composition whose id starts with a prefix, bundling once.
// node render_folder.mjs ep002- ../episodes/ep002/renders/remotion [id ...]
// COPY_TO=<dir>: copy each finished render there at once (Colab: Drive), so a closed tab loses at most one shot.
import { bundle } from "@remotion/bundler";
import { renderMedia, selectComposition, getCompositions } from "@remotion/renderer";
import path from "node:path";
import fs from "node:fs";
import "./ensure_static.mjs";

const [prefix, outDir, ...only] = process.argv.slice(2);
fs.mkdirSync(outDir, { recursive: true });
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts") });
const chromiumOptions = { gl: process.env.REMOTION_GL || "angle" }; // Colab CPU: REMOTION_GL=swangle
const chromeMode = process.env.REMOTION_CHROME_MODE || "headless-shell"; // angle-egl needs chrome-for-testing
const ids = (await getCompositions(serveUrl, { chromiumOptions, chromeMode }))
  .map((c) => c.id)
  .filter((id) => id.startsWith(prefix) && (only.length === 0 || only.includes(id)));
for (const id of ids) {
  const t = Date.now();
  if (process.env.SKIP_EXISTING && fs.existsSync(path.join(outDir, `${id}.mp4`))) { console.log(`SKIP ${id}`); continue; }
  const composition = await selectComposition({ serveUrl, id, chromiumOptions, chromeMode });
  await renderMedia({ serveUrl, composition, codec: "h264", chromiumOptions, chromeMode,
    concurrency: Number(process.env.REMOTION_CONCURRENCY) || null,
    timeoutInMilliseconds: 300000, // maps parse the Natural Earth 10m files on a 2-CPU Colab: well over the 30 s default
    x264Preset: "veryfast", crf: 18, // shots are re-encoded by rough_cut.py; a fast encode frees the 2 Colab CPUs for drawing
    outputLocation: path.join(outDir, `${id}.mp4`), muted: true });
  if (process.env.COPY_TO) {
    fs.mkdirSync(process.env.COPY_TO, { recursive: true });
    const dst = path.join(process.env.COPY_TO, `${id}.mp4`);
    fs.copyFileSync(path.join(outDir, `${id}.mp4`), `${dst}.part`);
    fs.renameSync(`${dst}.part`, dst);
  }
  console.log(`RENDERED ${id} ${composition.durationInFrames}f ${((Date.now() - t) / 1000).toFixed(0)}s`);
}
