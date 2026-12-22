<script setup>
// 后台管理框架（Day2 P0）：左侧导航 + 顶部管理栏 + 中间 router-view。
// 真实 Session 管理员登录；各页通过统一 API 客户端读写后端。
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getAdminUser, logoutAdmin } from '@/api/adminAuth'
import AdminIcon from '@/components/admin/AdminIcon.vue'

const route = useRoute()
const router = useRouter()
const adminUser = computed(() => getAdminUser())
const logoUrl = import.meta.env.BASE_URL + 'images/logo.svg'

const navGroups = [
  {
    title: '概览',
    items: [{ to: '/admin', label: '数据总览', icon: 'grid' }]
  },
  {
    title: '商品管理',
    items: [
      { to: '/admin/dishes', label: '菜品管理', icon: 'dish' },
      { to: '/admin/categories', label: '分类管理', icon: 'category' },
      { to: '/admin/tags', label: '标签管理', icon: 'tag' }
    ]
  },
  {
    title: '订单与用户',
    items: [
      { to: '/admin/orders', label: '订单管理', icon: 'order' },
      { to: '/admin/users', label: '用户管理', icon: 'user' }
    ]
  }
]

async function onLogout() {
  if (!window.confirm('确定退出后台登录吗？')) return
  try { await logoutAdmin(); router.push('/admin/login') }
  catch (error) { window.alert(error.message || '退出失败，请确认后端服务') }
}
</script>

<template>
  <div class="admin-shell">
    <!-- 左侧导航 -->
    <aside class="admin-sidebar">
      <div class="admin-brand">
        <img class="admin-brand-logo" :src="logoUrl" alt="外卖后台 Logo" />
        <div class="admin-brand-text">
          <div class="admin-brand-title">外卖后台管理</div>
          <div class="admin-brand-sub">Takeaway Admin</div>
        </div>
      </div>

      <nav class="admin-nav" aria-label="后台导航">
        <div v-for="group in navGroups" :key="group.title" class="nav-group">
          <div class="nav-group-title">{{ group.title }}</div>
          <router-link
            v-for="item in group.items"
            :key="item.to"
            :to="item.to"
            class="nav-item"
            :active-class="item.to === '/admin' ? '' : 'active'"
            :exact-active-class="item.to === '/admin' ? 'active' : ''"
          >
            <AdminIcon :name="item.icon" />
            <span>{{ item.label }}</span>
          </router-link>
        </div>
      </nav>

      <div class="admin-sidebar-foot">Django Session · 真实数据</div>
    </aside>

    <!-- 右侧主区域 -->
    <div class="admin-main">
      <header class="admin-topbar">
        <div class="admin-page-title">{{ route.meta.title || '后台管理' }}</div>
        <div class="admin-top-actions">
          <router-link to="/" class="admin-front-link">
            <AdminIcon name="home" />
            返回前台
          </router-link>
          <div class="admin-user">
            <span class="admin-avatar">{{ (adminUser?.name || adminUser?.username || '管').slice(0, 1) }}</span>
            <span class="admin-username">{{ adminUser?.name || adminUser?.username || '未登录' }}</span>
          </div>
          <button class="admin-logout" @click="onLogout">
            <AdminIcon name="logout" />
            退出
          </button>
        </div>
      </header>

      <main class="admin-content">
        <router-view />
      </main>
    </div>
  </div>
</template>
