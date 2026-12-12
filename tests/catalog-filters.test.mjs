import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { filterEntries, normalizeSearch } from '../catalog-filters.mjs';

const fixtures = [
  { name: 'Nam · Meshy 7.5 (Mixamo)', filename: 'meshy-55b1183c-walking.glb', category: 'characters', source: 'meshy', rigged: true, animated: true, bytes: 12200124 },
  { name: 'Nữ · Meshy 7.5', filename: 'female-fixed.glb', category: 'characters', source: 'meshy', rigged: false, animated: false, bytes: 15644048 },
];

test('Vietnamese search accepts accents, plain text and filenames', () => {
  assert.equal(normalizeSearch('Đầu GỐI'), 'dau goi');
  assert.equal(filterEntries(fixtures, { query: 'nu meshy' }).length, 1);
  assert.equal(filterEntries(fixtures, { query: 'mixamo' })[0].filename, 'meshy-55b1183c-walking.glb');
  assert.equal(filterEntries(fixtures, { query: 'female-fixed.glb' })[0].name, 'Nữ · Meshy 7.5');
});

test('Source, category, rig and animation filters combine', () => {
  assert.deepEqual(filterEntries(fixtures, { source: 'meshy', category: 'characters', state: 'animated' }).map(e => e.name), ['Nam · Meshy 7.5 (Mixamo)']);
  assert.equal(filterEntries(fixtures, { state: 'rigged' }).length, 1);
  assert.equal(filterEntries(fixtures, { state: 'static' }).length, 1);
  assert.equal(filterEntries(fixtures, { query: 'missing-model' }).length, 0);
});

test('Sorting preserves the original catalogue order and clear filters restores all', () => {
  assert.deepEqual(filterEntries(fixtures, { sort: 'small' }).map(e => e.bytes), [12200124, 15644048]);
  assert.deepEqual(filterEntries(fixtures, { sort: 'large' }).map(e => e.bytes), [15644048, 12200124]);
  assert.deepEqual(filterEntries(fixtures), fixtures);
});

test('Generated catalogue indexes existing Meshy GLB files with exact byte sizes', () => {
  const { sizes } = JSON.parse(fs.readFileSync(new URL('../source-catalog.json', import.meta.url), 'utf8'));
  const keys = Object.keys(sizes);
  assert.ok(keys.length >= 4);
  const root = fileURLToPath(new URL('..', import.meta.url));
  for (const urlPath of keys) {
    assert.ok(urlPath.endsWith('.glb'));
    const full = path.join(root, decodeURIComponent(urlPath.slice(1)));
    assert.equal(fs.statSync(full).size, sizes[urlPath]);
  }
});
