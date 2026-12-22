import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import './styles/main.css'
import './styles/detail.css'
import './styles/admin.css'
import './styles/front-pages.css'
import './styles/admin-crud.css'

// 仅注册路由；未引入 UI 组件库，样式全部使用原生 CSS
createApp(App).use(router).mount('#app')
