// Time the same frames of a few shots under one GPU/CPU setting, bundling once.
// node gpu_bench.mjs <gl> <chromeMode> <frames> id [id ...]
//   gl: swangle (CPU) | angle-egl (Linux GPU);  chromeMode: headless-shell | chrome-for-testing
// Prints one line per shot: "BENCH <gl> <chromeMode> <id> <seconds> s / <n> frames".
import { bundle } from "@remotion/bundler";
import { renderMedia, selectComposition } from "@remotion/renderer";
import path from "node:path";
import fs from "node:fs";

const [gl, chromeMode, frames, ...ids] = process.argv.slice(2);
const n = Number(frames);
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts") });
const chromiumOptions = { gl };
fs.mkdirSync("out/bench", { recursive: true });
for (const id of ids) {
  const composition = await selectComposition({ serveUrl, id, chromiumOptions, chromeMode });
  const t = Date.now();
  await renderMedia({ serveUrl, composition, codec: "h264", chromiumOptions, chromeMode,
    hardwareAcceleration: "if-possible", x264Preset: "veryfast", crf: 18,
    concurrency: Number(process.env.REMOTION_CONCURRENCY) || null,
    frameRange: [0, Math.min(n, composition.durationInFrames) - 1],
    outputLocation: `out/bench/${id}_${gl}.mp4`, muted: true });
  console.log(`BENCH ${gl} ${chromeMode} ${id} ${((Date.now() - t) / 1000).toFixed(1)} s / ${n} frames`);
}
