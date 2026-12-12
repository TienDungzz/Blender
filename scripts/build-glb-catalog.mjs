import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const url = file => '/' + file.replaceAll('\\', '/').split('/').map(encodeURIComponent).join('/');
const sizes = {};

function scanGlbSizes(directory) {
  if (!fs.existsSync(directory)) return;
  for (const item of fs.readdirSync(directory, { withFileTypes: true })) {
    const file = path.join(directory, item.name);
    if (item.isDirectory()) {
      scanGlbSizes(file);
    } else if (item.isFile() && path.extname(file).toLowerCase() === '.glb') {
      const stat = fs.statSync(file);
      const fd = fs.openSync(file, 'r');
      try {
        const header = Buffer.alloc(20);
        fs.readSync(fd, header, 0, 20, 0);
        if (header.readUInt32LE(0) !== 0x46546c67 || header.readUInt32LE(4) !== 2) {
          throw new Error(`Invalid GLB header: ${path.relative(root, file)}`);
        }
      } finally {
        fs.closeSync(fd);
      }
      sizes[url(path.relative(root, file))] = stat.size;
    }
  }
}

scanGlbSizes(path.join(root, 'art/work/meshy-characters'));
scanGlbSizes(path.join(root, 'public/models'));

fs.writeFileSync(path.join(root, 'source-catalog.json'), JSON.stringify({ entries: [], sizes }, null, 2) + '\n');
console.log(`GLB catalogue: ${Object.keys(sizes).length} GLB files indexed.`);
