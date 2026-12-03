// News-image entry for 3 December 2026 (Node 22, standard library only).
// Validates the drawn entry.png against the gate's limits, then copies it
// to the output directory. No network, no dependencies.
//
//   MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync } from "node:fs";
import { readFileSync, statSync } from "node:fs";
import { join } from "node:path";

const MAX_BYTES = 1048576;
const MAX_DIM = 1024;

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const IEND_TAIL = Buffer.from([
  0x00, 0x00, 0x00, 0x00, 0x49, 0x45, 0x4e, 0x44, 0xae, 0x42, 0x60, 0x82,
]);

function fail(message: string): never {
  console.error("entry refused: " + message);
  process.exit(1);
}

function entryPath(): string {
  return new URL("./entry.png", import.meta.url).pathname;
}

function outputDir(): string {
  return process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
}

function readIhdrDims(bytes: Buffer): [number, number] {
  if (!bytes.subarray(0, 8).equals(PNG_MAGIC)) {
    fail("not a PNG file (bad signature)");
  }
  if (bytes.toString("ascii", 12, 16) !== "IHDR") {
    fail("first PNG chunk is not IHDR");
  }
  const width = bytes.readUInt32BE(16);
  const height = bytes.readUInt32BE(20);
  return [width, height];
}

function checkPng(path: string): [number, number] {
  const size = statSync(path).size;
  if (size > MAX_BYTES) {
    fail(`picture is ${size} bytes, over the ${MAX_BYTES} cap`);
  }
  const bytes = readFileSync(path);
  const [width, height] = readIhdrDims(bytes);
  if (width > MAX_DIM || height > MAX_DIM) {
    fail(`picture is ${width}x${height}, over the ${MAX_DIM}x${MAX_DIM} cap`);
  }
  if (!bytes.subarray(bytes.length - 12).equals(IEND_TAIL)) {
    fail("PNG does not end with a whole IEND chunk");
  }
  return [width, height];
}

function run(): void {
  const source = entryPath();
  const [width, height] = checkPng(source);
  const dest = join(outputDir(), "entry.png");
  copyFileSync(source, dest);
  const outSize = statSync(dest).size;
  const srcSize = statSync(source).size;
  if (outSize !== srcSize) {
    fail(`copied ${outSize} bytes but the source holds ${srcSize}`);
  }
  console.log(`entry.png ${width}x${height}, ${outSize} bytes -> ${dest}`);
}

run();