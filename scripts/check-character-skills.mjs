import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';

const root = path.resolve(import.meta.dirname, '..');
const base = path.join(root, '.agents', 'skills');
const lock = JSON.parse(fs.readFileSync(path.join(base, 'upstream-lock.json'), 'utf8').replace(/^\uFEFF/, ''));
const expected = ['character-artist', 'cloth-sim', 'hair-groom', 'rigging'];
const failures = [];
for (const name of expected) {
  const filename = path.join(base, name, 'SKILL.md');
  if (!lock.skills.includes(name) || !fs.existsSync(filename)) failures.push(`Missing skill: ${name}`);
}
for (const entry of lock.files) {
  const filename = path.resolve(base, entry.path);
  if (!filename.startsWith(base + path.sep)) { failures.push(`Invalid path: ${entry.path}`); continue; }
  if (!fs.existsSync(filename)) { failures.push(`Missing: ${entry.path}`); continue; }
  const bytes = fs.readFileSync(filename);
  const hash = crypto.createHash('sha256').update(bytes).digest('hex');
  if (hash !== entry.sha256) failures.push(`Changed upstream file: ${entry.path}`);
  if (!filename.endsWith('.md')) continue;
  // Skill reference tables use backtick paths as well as Markdown links.
  const source = bytes.toString('utf8');
  const references = [...source.matchAll(/`((?:\.\.\/)?references\/[^`]+\.md)`/g)].map(m => m[1]);
  for (const relative of references) {
    if (!fs.existsSync(path.resolve(path.dirname(filename), relative))) failures.push(`Broken reference: ${entry.path} -> ${relative}`);
  }
}
for (const relative of ['AGENTS.md', 'docs/3d/character-workflow.md']) {
  if (!fs.existsSync(path.join(root, relative))) failures.push(`Missing workflow: ${relative}`);
}
if (failures.length) {
  console.error(failures.join('\n'));
  process.exitCode = 1;
} else {
  console.log(`PASS: ${expected.length} skills, ${lock.files.length} pinned files, reference paths and workflow documents.`);
}
