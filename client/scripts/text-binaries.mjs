// For a host that serves no binary files (a Claude artifact): write each lesson.bin in a built site as
// base64 text beside it, lesson.bin.base64.txt, and remove the binary. The client reads the text when
// it finds no lesson.bin (src/lesson/package.ts). Usage: node scripts/text-binaries.mjs dist
import { readdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const root = process.argv[2] ?? 'dist';
const walk = (folder) => readdirSync(folder).flatMap((name) => {
  const path = join(folder, name);
  return statSync(path).isDirectory() ? walk(path) : [path];
});
for (const path of walk(root).filter((file) => file.endsWith('.bin'))) {
  writeFileSync(`${path}.base64.txt`, `${readFileSync(path).toString('base64')}\n`);
  rmSync(path);
  console.log(`text-binaries: ${path}`);
}
