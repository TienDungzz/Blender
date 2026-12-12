import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
const root = process.cwd();
const types = {'.html':'text/html; charset=utf-8','.css':'text/css; charset=utf-8','.mjs':'text/javascript; charset=utf-8','.js':'text/javascript; charset=utf-8','.json':'application/json; charset=utf-8','.png':'image/png','.glb':'model/gltf-binary'};
const server = http.createServer((req,res)=>{
  let pathname;
  try { pathname = decodeURIComponent(new URL(req.url,'http://localhost').pathname); } catch {res.writeHead(400).end();return;}
  const file = path.resolve(root, '.' + (pathname==='/'?'/index.html':pathname));
  const relative = path.relative(root,file);
  if(relative.startsWith('..') || path.isAbsolute(relative) || relative.split(path.sep).some(p=>p.startsWith('.'))){res.writeHead(403).end();return;}
  fs.stat(file,(error,stat)=>{
    if(error || !stat.isFile()){res.writeHead(404).end('Not found');return;}
    const liveCode=['.html','.css','.mjs','.js','.json'].includes(path.extname(file));
    res.writeHead(200,{'Content-Type':types[path.extname(file)] || 'application/octet-stream','Content-Length':stat.size,...(liveCode?{'Cache-Control':'no-store'}:{})});
    if(req.method==='HEAD')res.end();else fs.createReadStream(file).pipe(res);
  });
});
let port = Number(process.env.PORT || 4173);
if (!Number.isInteger(port) || port < 1 || port > 65535) {
  console.error('PORT phải là số nguyên từ 1 đến 65535.');
  process.exit(1);
}
let retries = 0;
server.on('error', error => {
  if (error.code === 'EADDRINUSE' && retries < 20 && port < 65535) {
    console.log(`Cổng ${port} đang được dùng, thử cổng ${port + 1}…`);
    retries++;
    server.listen(++port, '127.0.0.1');
    return;
  }
  console.error(`Không thể mở trình xem: ${error.message}`);
  process.exitCode = 1;
});
server.on('listening', () => console.log(`Character Studio: http://127.0.0.1:${server.address().port}`));
server.listen(port, '127.0.0.1');
