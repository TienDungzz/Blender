import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';

test('Vietnamese UI sources are valid UTF-8 without Windows-1252 mojibake', () => {
  const decoder = new TextDecoder('utf-8', { fatal: true });
  for (const file of ['index.html', 'viewer.mjs', 'catalog-filters.mjs']) {
    const text = decoder.decode(fs.readFileSync(new URL('../' + file, import.meta.url)));
    assert.doesNotMatch(text, /\u00c3[\u0080-\u00bf]|\u00c2[\u0080-\u00bf]|\u00e1[\u00ba\u00bb]|\ufffd/, file);
  }
  const viewer = fs.readFileSync(new URL('../viewer.mjs', import.meta.url), 'utf8');
  assert.ok(viewer.includes('Nam · Meshy 7.5'));
  assert.ok(viewer.includes('Nữ · Meshy 7.5'));
  assert.ok(viewer.includes('Xoay 360°'));
});
