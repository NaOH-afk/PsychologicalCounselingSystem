import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// https://vite.dev/config/
export default defineConfig({
  plugins: [vue()],
  // 设置启动端口号——默认5173
  server: {
    host: 'localhost',
    port: 8080,
    open: true,  // 自动打开浏览器
  },
})
