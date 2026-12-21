import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { fileURLToPath, URL } from 'node:url'

// 团队统一前端工程配置（takeaway-system/frontend）
// 说明：本项目为纯前端工程，未修改 backend 目录与任何团队公共配置。
export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    }
  },
  server: {
    host: '0.0.0.0',
    port: 5173,
    open: false
    // 后续对接 Django 时，如后端存在跨域问题，可在此增加 /api 代理：
    // proxy: { '/api': { target: 'http://127.0.0.1:8000', changeOrigin: true } }
  },
  build: {
    outDir: 'dist',
    sourcemap: false
  }
})
