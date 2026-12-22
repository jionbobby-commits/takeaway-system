<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useCart } from '@/composables/useCart'
import { useSearch } from '@/composables/useSearch'
import { getUser, logoutUser } from '@/api/userAuth'
import { STATIC_DEMO } from '@/config/runtime'

const logoUrl = import.meta.env.BASE_URL + 'images/logo.svg'

const router = useRouter()
const { totalCount } = useCart()
const { keyword } = useSearch()
// getter 读取 reactive authState：登录/退出或 401 过期后，导航栏无需刷新即可更新。
const user = computed(() => getUser())
function go(path) { router.push(path) }
async function onLogout() {
  if (!window.confirm('确定退出登录吗？')) return
  try { await logoutUser(); router.push('/') }
  catch (error) { window.alert(error.message || '退出失败，请确认后端服务') }
}
</script>

<template>
  <header class="top-nav">
    <div class="nav-inner">
      <div class="brand" @click="go('/')">
        <img class="brand-logo" :src="logoUrl" alt="外卖点餐系统 Logo" />
        <span class="brand-name">外卖点餐</span>
      </div>
      <div class="search-box">
        <span class="search-icon" aria-hidden="true">🔍</span>
        <input v-model="keyword" type="text" placeholder="搜索菜品名称" aria-label="搜索菜品" />
        <button v-if="keyword" class="search-clear" aria-label="清空搜索" @click="keyword = ''">×</button>
      </div>
      <nav class="nav-links">
        <router-link to="/" class="nav-link">首页</router-link>
        <template v-if="!STATIC_DEMO">
          <router-link to="/orders" class="nav-link">订单</router-link>
          <router-link to="/user" class="nav-link">我的</router-link>
        </template>
      </nav>
      <div class="nav-user-area">
        <span v-if="STATIC_DEMO" class="nav-link nav-static-badge">只读展示</span>
        <template v-else-if="user">
          <router-link to="/user" class="nav-link nav-user-name" :title="user.username">👤 {{ user.username }}</router-link>
          <button class="nav-link nav-logout" @click="onLogout">退出</button>
        </template>
        <template v-else>
          <router-link to="/login" class="nav-link">登录</router-link>
          <router-link to="/register" class="nav-link nav-register">注册</router-link>
        </template>
      </div>
      <button class="cart-entry" aria-label="购物车" @click="go('/cart')">
        <span aria-hidden="true">🛒</span>
        <span v-if="totalCount > 0" class="cart-badge">{{ totalCount }}</span>
      </button>
    </div>
  </header>
</template>
