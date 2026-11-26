// Copy the committed lesson packages into public/lessons/, where the app loads them from.
// Built packages are not committed there (see .gitignore); `orgoxr package` writes straight into it.
import { cpSync, existsSync, readdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const client = dirname(dirname(fileURLToPath(import.meta.url)));
const fixtures = join(client, 'tests', 'fixtures');
for (const lesson of readdirSync(fixtures)) {
  if (!existsSync(join(fixtures, lesson, 'manifest.json'))) continue;
  cpSync(join(fixtures, lesson), join(client, 'public', 'lessons', lesson), { recursive: true });
  console.log(`lessons: ${lesson}`);
}
