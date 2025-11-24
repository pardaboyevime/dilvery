import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    host: true, // ✅ allows access via your local IP or tunnel
    port: 5173, // optional
    allowedHosts: [
      'localhost',
      '127.0.0.1',
      'clergylike-rocky-collegiately.ngrok-free.dev' // ✅ your ngrok domain
    ]
  }
})
