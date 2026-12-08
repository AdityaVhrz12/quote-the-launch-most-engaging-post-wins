import { chmodSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';

const sourceRoot = process.env.MAKEFUN_BOT_DIR || '/bot';
const outputRoot = process.env.MAKEFUN_OUTPUT_DIR || '/output';

const inputPath = resolve(sourceRoot, 'POST.json');
const outputPath = resolve(outputRoot, 'POST.json');

interface PostLinkFile {
  url: string;
}

function parsePostFile(rawBytes: Buffer): PostLinkFile {
  const parsed: unknown = JSON.parse(rawBytes.toString('utf8'));
  if (typeof parsed !== 'object' || parsed === null || Array.isArray(parsed)) {
    throw new Error('POST.json must be a JSON object');
  }
  const url = (parsed as Record<string, unknown>).url;
  if (typeof url !== 'string' || url.trim().length === 0) {
    throw new Error('POST.json must contain a non-empty string "url" field');
  }
  return { url };
}

function main(): void {
  process.umask(0o022);

  const rawBytes = readFileSync(inputPath);
  parsePostFile(rawBytes);

  mkdirSync(outputRoot, { recursive: true, mode: 0o755 });
  chmodSync(outputRoot, 0o755);

  writeFileSync(outputPath, rawBytes, { mode: 0o644 });
  chmodSync(outputPath, 0o644);
}

try {
  main();
} catch (error) {
  const message = error instanceof Error ? error.message : String(error);
  process.stderr.write(`Failed to emit POST.json: ${message}\n`);
  process.exit(1);
}
