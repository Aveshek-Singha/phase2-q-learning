import {defineConfig} from 'vite';
import {fileURLToPath} from 'node:url';

const shared = fileURLToPath(new URL('../extension/', import.meta.url));
export default defineConfig({
  server: {fs: {allow: ['.', shared]}},
});
