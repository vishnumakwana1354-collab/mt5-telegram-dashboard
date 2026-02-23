import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    port: 3000,
    // Se 'all' non funziona, inserisci l'indirizzo specifico tra array
    allowedHosts: [
      'macy-tetrarchical-carmine.ngrok-free.dev',
      'localhost'
    ],
    proxy: {
      '/api': {
        target: 'http://localhost:5000',
        changeOrigin: true
      }
    },
    host: true, 
    hmr: {
        host: 'macy-tetrarchical-carmine.ngrok-free.dev',
        protocol: 'wss' // Necessario per il refresh automatico via ngrok
    }
  }
})