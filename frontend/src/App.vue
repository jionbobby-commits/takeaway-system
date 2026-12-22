<template>
  <div v-if="STATIC_DEMO" class="static-demo-banner" role="status">
    <strong>只读静态展示</strong>
    GitHub Pages 仅展示随构建发布的种子快照，未连接线上 Django；登录、注册、下单和管理后台请使用本地完整版。
  </div>
  <router-view />
</template>

<script setup>
// GitHub Pages 静态模式才显示全站提示；本地开发/预览不注入任何 Mock。
import { STATIC_DEMO } from '@/config/runtime'
</script>
