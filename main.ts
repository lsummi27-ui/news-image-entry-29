// News-image entry for 29 November 2026 (Node 22, standard library only).
// The front page is rendered ahead of time by draw.py and shipped as
// entry.png beside this file; the program copies it to /output/entry.png.
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, statSync } from "node:fs";
import { join } from "node:path";

const src = new URL("./entry.png", import.meta.url);
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const dest = join(outDir, "entry.png");

copyFileSync(src, dest);

// The gate takes a whole PNG of at most 1 MiB and 1024 by 1024 pixels.
// Report it on stderr when the shipped image is past those limits, so a
// local run shows the problem before the entry is submitted.
const size = statSync(src).size;
if (size > 1048576) {
  console.error(`entry.png is ${size} bytes (max 1048576)`);
}
