// Close a headless Chrome and remove its throwaway profile (about 64 MB each). Its helpers may still write for a moment, so try again.
import {rmSync} from 'node:fs';
export async function tidy(chrome, dir) {
  chrome.kill();
  for (let i = 0; i < 20; i++) {
    await new Promise(r => setTimeout(r, 250));
    try { rmSync(dir, {recursive: true, force: true}); return; } catch {}
  }
  console.warn('could not remove ' + dir);
}
