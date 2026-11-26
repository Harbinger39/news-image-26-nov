// Copies entry.png, the 26 November 2026 news-image entry, into the
// make.fun output directory. Node 22+, standard library only.
//
// Run it with MAKEFUN_OUTPUT_DIR set to the destination folder; when
// that variable is absent the copy goes to /output:
//
//   MAKEFUN_OUTPUT_DIR=/output node main.ts
//
// Before copying, the image is checked: it must be a PNG, exactly
// 1024 by 1024 pixels, and no bigger than 1 MiB. A file that fails any
// of those checks is rejected with a non-zero exit code and nothing
// is copied.

import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const ONE_MIB = 1024 * 1024;
const SIDE_PX = 1024;

// PNG signature bytes, then the IHDR chunk: a 4-byte length, the four
// letters "IHDR", then width and height as 4-byte big-endian integers.
const PNG_MAGIC = Buffer.from([
  0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
]);

function die(message: string): never {
  console.error(`main.ts: ${message}`);
  process.exit(1);
}

function main(): void {
  const here = dirname(fileURLToPath(import.meta.url));
  const src = join(here, "entry.png");

  let info;
  try {
    info = statSync(src);
  } catch {
    die(`entry.png not found next to main.ts (${src})`);
  }
  if (info.size > ONE_MIB) {
    die(`entry.png is ${info.size} bytes, over the 1 MiB limit`);
  }

  const data = readFileSync(src);
  if (data.length < 33 || !data.subarray(0, 8).equals(PNG_MAGIC)) {
    die("entry.png is not a PNG file");
  }
  if (data.toString("ascii", 12, 16) !== "IHDR") {
    die("entry.png has no IHDR chunk where one was expected");
  }
  const w = data.readUInt32BE(16);
  const h = data.readUInt32BE(20);
  if (w !== SIDE_PX || h !== SIDE_PX) {
    die(`entry.png is ${w}x${h}, expected ${SIDE_PX}x${SIDE_PX}`);
  }

  const destDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
  mkdirSync(destDir, { recursive: true });
  const dest = join(destDir, "entry.png");
  copyFileSync(src, dest);
  console.log(`main.ts: copied entry.png (${info.size} bytes) to ${dest}`);
}

main();
