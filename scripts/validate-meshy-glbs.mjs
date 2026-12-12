import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const validator = require(path.join(root, '.npm-cache/model-tools/node_modules/gltf-validator'));

const targets = [
  'art/work/meshy-characters/male/rigged/meshy-55b1183c.glb',
  'art/work/meshy-characters/male/rigged/meshy-55b1183c-walking.glb',
  'art/work/meshy-characters/male/rigged/meshy-55b1183c-running.glb',
  'art/work/meshy-characters/female/female-fixed.glb',
];

let failed = false;
for (const rel of targets) {
  const full = path.join(root, rel);
  if (!fs.existsSync(full)) {
    console.error(`Missing GLB: ${rel}`);
    failed = true;
    continue;
  }
  const bytes = fs.readFileSync(full);
  const report = await validator.validateBytes(new Uint8Array(bytes));
  console.log(`${rel}: ${bytes.length} bytes, tris=${report.info.totalTriangleCount}, errors=${report.issues.numErrors}, warnings=${report.issues.numWarnings}`);
  if (report.issues.numErrors > 0) failed = true;
}

if (failed) process.exit(1);
