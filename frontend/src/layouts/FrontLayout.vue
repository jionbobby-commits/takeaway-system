<script setup>
import TopNav from '@/components/TopNav.vue'
</script>
<template>
  <div class="front-layout">
    <TopNav />
    <main class="front-main"><router-view /></main>
    <footer class="page-footer">外卖点餐系统 · Python + Django · Vue 3 + Vite · SQLite</footer>
  </div>
</template>
