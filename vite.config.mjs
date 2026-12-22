import path from 'path';
import { fileURLToPath } from 'url';
import { defineConfig } from 'vite';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

export default defineConfig({
  root: path.resolve(__dirname, 'web_build'),
  publicDir: path.resolve(__dirname, 'web_build/public'),
  resolve: {
    alias: [
      // Replace the 1.21 MB pre-bundled vendor file with tree-shaken Firebase SDK imports during web build
      // while preserving static/js/vendor/firebase.js intact for Flask and Node .mjs tests.
      {
        find: /^\.\/vendor\/firebase\.js$/,
        replacement: path.resolve(__dirname, 'scripts/firebase_entry.js')
      },
      {
        find: '/static',
        replacement: path.resolve(__dirname, 'static')
      }
    ]
  },
  server: {
    port: 5173,
    open: false,
    fs: {
      allow: [__dirname]
    }
  },
  preview: {
    port: 4173
  },
  build: {
    outDir: path.resolve(__dirname, 'dist'),
    emptyOutDir: true,
    sourcemap: false,
    target: 'es2020',
    rollupOptions: {
      input: path.resolve(__dirname, 'web_build/index.html'),
      output: {
        manualChunks: {
          firebase: ['firebase/app', 'firebase/auth', 'firebase/firestore']
        }
      }
    }
  }
});
