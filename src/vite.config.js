import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { resolve } from 'path'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': resolve(__dirname, './')
    }
  },
  css: {
    preprocessorOptions: {
      scss: {
        // 静默 Sass 弃用警告
        silenceDeprecations: ['legacy-js-api']
      }
    }
  },
  server: {
    port: 3001,
    proxy: {
      '/api1': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api1/, '')
      }
    }
  }
})

