import { defineConfig } from 'vite';
// Relative base so the built game also works from itch.io or a sub-folder.
export default defineConfig({ base: './', server: { host: '0.0.0.0', port: 5199, strictPort: true }, preview: { host: '0.0.0.0', port: 4173, strictPort: true }, build: { chunkSizeWarningLimit: 2500 } });
