<script setup>
import { useRoute, useRouter } from 'vue-router'

// 后续迭代页面的统一占位视图（购物车 / 订单 / 用户 / 登录）
const route = useRoute()
const router = useRouter()
</script>

<template>
  <div class="placeholder-page">
    <div class="placeholder-card">
      <div class="placeholder-emoji" aria-hidden="true">🚧</div>
      <h2>{{ route.meta.placeholder || route.meta.title || '模块建设中' }}</h2>
      <p>该页面为后续迭代预留，本轮优先完成前台首页初版与 Django 接口预留。</p>
      <button class="back-btn" @click="router.push('/')">返回首页</button>
    </div>
  </div>
</template>
