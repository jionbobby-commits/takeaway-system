import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { fileURLToPath, URL } from 'node:url'

// 开发与本地预览使用同源 /api 代理到 Django，浏览器无需跨域；Host 保持 127.0.0.1:5173 以通过 CSRF Origin 校验。
const apiProxy = {
  '/api': { target: 'http://127.0.0.1:8000', changeOrigin: false }
}
export default defineConfig({
  // GitHub Actions 为 Pages 传入 /takeaway-system/；本地不传时保持根路径。
  base: process.env.VITE_BASE_PATH || '/',
  plugins: [vue()],
  resolve: { alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) } },
  server: { host: '127.0.0.1', port: 5173, strictPort: true, open: false, proxy: apiProxy },
  preview: { host: '127.0.0.1', port: 4173, strictPort: true, proxy: apiProxy },
  build: { outDir: 'dist', sourcemap: false }
})
