import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '@/views/HomeView.vue'
import PlaceholderView from '@/views/PlaceholderView.vue'

// 路由表：本轮只交付首页；购物车/订单/用户/登录为后续迭代预留占位页，
// 避免导航点击后出现 404。对接 Django 后逐步替换为真实页面。
const routes = [
  {
    path: '/',
    name: 'home',
    component: HomeView,
    meta: { title: '首页' }
  },
  {
    path: '/cart',
    name: 'cart',
    component: PlaceholderView,
    meta: { title: '购物车', placeholder: '购物车' }
  },
  {
    path: '/orders',
    name: 'orders',
    component: PlaceholderView,
    meta: { title: '订单中心', placeholder: '订单中心' }
  },
  {
    path: '/user',
    name: 'user',
    component: PlaceholderView,
    meta: { title: '用户中心', placeholder: '用户中心' }
  },
  {
    path: '/login',
    name: 'login',
    component: PlaceholderView,
    meta: { title: '登录', placeholder: '登录 / 注册' }
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/'
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 全局后置守卫：根据路由 meta.title 更新浏览器标签标题
router.afterEach((to) => {
  const title = to.meta?.title
  document.title = title ? `${title} - 外卖点餐系统` : '外卖点餐系统'
})

export default router
