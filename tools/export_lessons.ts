// Export the Inkbloom app's how-to lessons to the site's guides/lessons.json.
// Run it from the Inkbloom repo's root, with that repo's tsx:
//
//   node_modules/.bin/tsx <path to raddgames-site>/tools/export_lessons.ts <path to raddgames-site>/guides/lessons.json
//
// The lessons are pure data (apps/mobile/src/features/howto/lessons), so nothing else from the app is loaded.
import { writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

(async () => {
  const out = process.argv[2];
  if (!out) throw new Error('usage: tsx export_lessons.ts <output lessons.json>');
  const index = resolve(process.cwd(), 'apps/mobile/src/features/howto/lessons/index.ts');
  const { LESSONS } = await import(pathToFileURL(index).href);
  writeFileSync(out, JSON.stringify(LESSONS, null, 1));
  console.log(Object.entries(LESSONS).map(([k, l]) => `${k}:${(l as { steps: unknown[] }).steps.length}`).join(' '));
})();
