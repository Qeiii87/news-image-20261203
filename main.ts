import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = fileURLToPath(new URL(".", import.meta.url));
const SRC = join(HERE, "entry.png");
const OUT_NAME = "entry.png";
const MAX_BYTES = 1024 * 1024;
const MAX_SIDE = 1024;

function die(msg: string): never {
  console.error("entry failed:", msg);
  process.exit(1);
}

function dims(buf: Buffer): { w: number; h: number } {
  const sig = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
  if (buf.length < 33 || !buf.subarray(0, 8).equals(sig)) die("not a PNG file");
  if (buf.toString("ascii", 12, 16) !== "IHDR") die("first chunk is not IHDR");
  return { w: buf.readUInt32BE(16), h: buf.readUInt32BE(20) };
}

function run(): void {
  if (!existsSync(SRC)) die("entry.png missing next to main.ts");
  const bytes = statSync(SRC).size;
  if (bytes > MAX_BYTES) die(`entry.png is ${bytes} bytes, over the 1 MiB cap`);
  const { w, h } = dims(readFileSync(SRC));
  if (w > MAX_SIDE || h > MAX_SIDE) die(`entry.png is ${w}x${h}, over 1024x1024`);
  const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
  mkdirSync(outDir, { recursive: true });
  copyFileSync(SRC, join(outDir, OUT_NAME));
  console.log(`ok: entry.png ${w}x${h}, ${bytes} bytes -> ${outDir}`);
}

run();
