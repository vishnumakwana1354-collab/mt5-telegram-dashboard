import { defineConfig, loadEnv } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, '../', '')

  let ngrokHost = null
  if (env.WEBAPP_URL) {
    try {
      ngrokHost = new URL(env.WEBAPP_URL).hostname
    } catch (e) {
      console.warn('⚠️ WEBAPP_URL non è un URL valido:', env.WEBAPP_URL)
    }
  }

  return {
    plugins: [vue()],
    server: {
      port: 3000,
      host: true,
      allowedHosts: [
        'localhost',
        ...(ngrokHost ? [ngrokHost] : [])
      ],
      proxy: {
        '/api': {
          target: 'http://localhost:5000',
          changeOrigin: true
        }
      },
      hmr: ngrokHost
        ? { host: ngrokHost, protocol: 'wss' }
        : {}
    }
  }
})