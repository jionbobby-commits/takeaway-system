import { createRouter, createWebHistory, createWebHashHistory } from 'vue-router'
import { getCurrentUser } from '@/api/userAuth'
import FrontLayout from '@/layouts/FrontLayout.vue'
import HomeView from '@/views/HomeView.vue'
import DishDetailView from '@/views/DishDetailView.vue'
import CartView from '@/views/CartView.vue'
import OrderListView from '@/views/OrderListView.vue'
import OrderDetailView from '@/views/OrderDetailView.vue'
import UserCenterView from '@/views/UserCenterView.vue'
import LoginView from '@/views/auth/LoginView.vue'
import RegisterView from '@/views/auth/RegisterView.vue'
import AdminLayout from '@/layouts/AdminLayout.vue'
import AdminDashboardView from '@/views/admin/AdminDashboardView.vue'
import AdminLoginView from '@/views/admin/AdminLoginView.vue'
import AdminDishView from '@/views/admin/AdminDishView.vue'
import AdminCategoryView from '@/views/admin/AdminCategoryView.vue'
import AdminTagView from '@/views/admin/AdminTagView.vue'
import AdminOrderView from '@/views/admin/AdminOrderView.vue'
import AdminUserView from '@/views/admin/AdminUserView.vue'

const routes = [
  {
    path: '/', component: FrontLayout,
    children: [
      { path: '', name: 'home', component: HomeView, meta: { title: '首页' } },
      { path: 'cart', name: 'cart', component: CartView, meta: { title: '购物车' } },
      { path: 'orders', name: 'orders', component: OrderListView, meta: { title: '订单中心', requiresAuth: true } },
      { path: 'orders/:id', name: 'order-detail', component: OrderDetailView, meta: { title: '订单详情', requiresAuth: true } },
      { path: 'user', name: 'user', component: UserCenterView, meta: { title: '个人中心', requiresAuth: true } }
    ]
  },
  { path: '/dish/:id', name: 'dish-detail', component: DishDetailView, meta: { title: '菜品详情' } },
  { path: '/login', name: 'login', component: LoginView, meta: { title: '用户登录' } },
  { path: '/register', name: 'register', component: RegisterView, meta: { title: '用户注册' } },
  { path: '/admin/login', name: 'admin-login', component: AdminLoginView, meta: { title: '管理员登录' } },
  {
    path: '/admin', component: AdminLayout, meta: { requiresAdmin: true, title: '后台管理' },
    children: [
      { path: '', name: 'admin-dashboard', component: AdminDashboardView, meta: { title: '数据总览' } },
      { path: 'orders', name: 'admin-orders', component: AdminOrderView, meta: { title: '订单管理' } },
      { path: 'dishes', name: 'admin-dishes', component: AdminDishView, meta: { title: '菜品管理' } },
      { path: 'categories', name: 'admin-categories', component: AdminCategoryView, meta: { title: '分类管理' } },
      { path: 'tags', name: 'admin-tags', component: AdminTagView, meta: { title: '标签管理' } },
      { path: 'users', name: 'admin-users', component: AdminUserView, meta: { title: '用户管理' } }
    ]
  },
  { path: '/:pathMatch(.*)*', redirect: '/' }
]
// GitHub Pages 无 SPA 重写：仅显式 VITE_ROUTER_MODE=hash 时用 hash 路由，刷新子页面不 404。
// 本地 dev/preview 默认 history 模式与真实后端同源路径不变。
const history = import.meta.env.VITE_ROUTER_MODE === 'hash'
  ? createWebHashHistory(import.meta.env.BASE_URL)
  : createWebHistory(import.meta.env.BASE_URL)
const router = createRouter({ history, routes })

// Session Cookie 是权威；每次进入受保护路由或登录页都询问后端 /auth/me/，不信任本地旧标记。
router.beforeEach(async (to) => {
  const loginPath = ['/login', '/register', '/admin/login'].includes(to.path)
  if (!to.meta.requiresAuth && !to.meta.requiresAdmin && !loginPath) return true
  let user = null
  try { user = await getCurrentUser() }
  catch (error) {
    if (loginPath) return true
    const target = to.meta.requiresAdmin ? '/admin/login' : '/login'
    return { path: target, query: { redirect: to.fullPath, offline: '1' } }
  }
  if (to.meta.requiresAuth && !user) return { path: '/login', query: { redirect: to.fullPath } }
  if (to.meta.requiresAdmin && !user?.is_admin) {
    return { path: '/admin/login', query: { redirect: to.fullPath, reason: user ? 'forbidden' : 'login' } }
  }
  if ((to.path === '/login' || to.path === '/register') && user) return { path: '/user' }
  if (to.path === '/admin/login' && user?.is_admin) return { path: '/admin' }
  return true
})
router.afterEach((to) => { document.title = to.meta?.title ? to.meta.title + ' - 外卖点餐系统' : '外卖点餐系统' })
export default router
