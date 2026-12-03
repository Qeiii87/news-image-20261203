import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";

const SRC = "entry.png";
const MAX_BYTES = 1024 * 1024;
const MAX_SIDE = 1024;

function fail(message: string): never {
  console.error("entry check failed:", message);
  process.exit(1);
}

function pngDims(buf: Buffer): { w: number; h: number } {
  const magic = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
  if (buf.length < 33 || !buf.subarray(0, 8).equals(magic)) {
    fail("not a PNG (bad signature)");
  }
  if (buf.toString("ascii", 12, 16) !== "IHDR") {
    fail("first chunk is not IHDR");
  }
  return { w: buf.readUInt32BE(16), h: buf.readUInt32BE(20) };
}

function main(): void {
  if (!existsSync(SRC)) {
    fail("entry.png missing — run python3 draw_image.py first");
  }
  const size = statSync(SRC).size;
  if (size > MAX_BYTES) {
    fail(`entry.png is ${size} bytes, over the 1 MiB cap`);
  }
  const { w, h } = pngDims(readFileSync(SRC));
  if (w > MAX_SIDE || h > MAX_SIDE) {
    fail(`entry.png is ${w}x${h}, over the 1024x1024 cap`);
  }
  const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
  mkdirSync(outDir, { recursive: true });
  copyFileSync(SRC, join(outDir, "entry.png"));
  console.log(`ok: entry.png ${w}x${h}, ${size} bytes -> ${outDir}`);
}

main();
