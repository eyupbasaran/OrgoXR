// Copy the committed lesson packages into public/lessons/, where the app loads them from, and list
// every package found there in public/lessons/index.json, for the lesson links in the page header.
// Built packages are not committed there (see .gitignore); `orgoxr build` writes straight into it.
import { cpSync, existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const client = dirname(dirname(fileURLToPath(import.meta.url)));
const fixtures = join(client, 'tests', 'fixtures');
const lessons = join(client, 'public', 'lessons');
mkdirSync(lessons, { recursive: true });
for (const lesson of readdirSync(fixtures)) {
  if (!existsSync(join(fixtures, lesson, 'manifest.json'))) continue;
  cpSync(join(fixtures, lesson), join(lessons, lesson), { recursive: true });
  console.log(`lessons: ${lesson}`);
}
const index = readdirSync(lessons)
  .filter((lesson) => existsSync(join(lessons, lesson, 'manifest.json')))
  .sort((a, b) => a.localeCompare(b, 'en', { numeric: true })) // r9 before r10
  .map((lesson) => {
    const { title, module } = JSON.parse(readFileSync(join(lessons, lesson, 'manifest.json'), 'utf8'));
    return { id: lesson, title, module };
  });
writeFileSync(join(lessons, 'index.json'), `${JSON.stringify(index, null, 2)}\n`);
