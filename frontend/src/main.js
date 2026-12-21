import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import './styles/main.css'

// 首页初版：仅注册路由；未引入 UI 组件库，样式全部使用原生 CSS
createApp(App).use(router).mount('#app')
