import basicSsl from '@vitejs/plugin-basic-ssl';
import { defineConfig } from 'vite';

// `npm run quest` serves over HTTPS on the local network: Quest Browser starts WebXR only in a
// secure context. The certificate is self-signed, so the headset asks once to proceed.
export default defineConfig(({ mode }) => ({
  base: './',
  plugins: mode === 'quest' ? [basicSsl()] : [],
  server: { host: mode === 'quest' ? true : 'localhost', port: 5173 },
  build: { chunkSizeWarningLimit: 800 }, // three.js alone is about 600 kB minified
}));
