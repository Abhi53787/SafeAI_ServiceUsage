import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const root = path.dirname(fileURLToPath(import.meta.url));
const frontend = path.join(root, 'frontend');
const processes = [
  spawn('python', ['-m', 'uvicorn', 'backend.app:app', '--reload'], { cwd: root, stdio: 'inherit' }),
  spawn(process.execPath, [path.join(frontend, 'node_modules/vite/bin/vite.js'), '--host', '0.0.0.0'], { cwd: frontend, stdio: 'inherit' }),
];

let stopping = false;
function stop(code = 0) {
  if (stopping) return;
  stopping = true;
  for (const child of processes) if (child.exitCode === null) child.kill();
  process.exitCode = code;
}
for (const child of processes) {
  child.on('error', (error) => { console.error(error); stop(1); });
  child.on('exit', (code) => { if (!stopping && code !== 0) stop(code ?? 1); });
}
process.on('SIGINT', () => stop(0));
process.on('SIGTERM', () => stop(0));
