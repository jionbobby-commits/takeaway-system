<script setup>
import { useRouter } from 'vue-router'
import { useCart } from '@/composables/useCart'

// 顶部导航栏：品牌 Logo、菜品搜索框、前台导航、购物车入口（角标为本地购物车数量）
const router = useRouter()
const { totalCount } = useCart()

const props = defineProps({
  keyword: { type: String, default: '' }
})
const emit = defineEmits(['update:keyword'])

function onInput(event) {
  emit('update:keyword', event.target.value)
}

function go(path) {
  router.push(path)
}
</script>

<template>
  <header class="top-nav">
    <div class="nav-inner">
      <div class="brand" @click="go('/')">
        <img class="brand-logo" src="/images/logo.svg" alt="外卖点餐系统 Logo" />
        <span class="brand-name">外卖点餐</span>
      </div>

      <div class="search-box">
        <span class="search-icon" aria-hidden="true">🔍</span>
        <input
          :value="props.keyword"
          type="text"
          placeholder="搜索菜品，如：汉堡 / 奶茶"
          aria-label="搜索菜品"
          @input="onInput"
        />
        <button
          v-if="props.keyword"
          class="search-clear"
          aria-label="清空搜索"
          @click="emit('update:keyword', '')"
        >
          ×
        </button>
      </div>

      <nav class="nav-links">
        <router-link to="/" class="nav-link">首页</router-link>
        <router-link to="/orders" class="nav-link">订单</router-link>
        <router-link to="/user" class="nav-link">我的</router-link>
      </nav>

      <button class="cart-entry" aria-label="购物车" @click="go('/cart')">
        <span aria-hidden="true">🛒</span>
        <span v-if="totalCount > 0" class="cart-badge">{{ totalCount }}</span>
      </button>
    </div>
  </header>
</template>
