<script setup>
import { ref, watch, onMounted, onBeforeUnmount } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getDishDetail } from '@/api/dish'
import { errorText } from '@/api/request'
import { useCart } from '@/composables/useCart'
import { STATIC_DEMO } from '@/config/runtime'
const route = useRoute(); const router = useRouter(); const { addItem } = useCart()
const dish = ref(null); const loading = ref(true); const errorMsg = ref(''); const notFound = ref(false); const quantity = ref(1); const addedTip = ref('')
let tipTimer = null
async function loadDetail() {
  loading.value = true; errorMsg.value = ''; notFound.value = false; dish.value = null; quantity.value = 1
  try { dish.value = await getDishDetail(route.params.id) }
  catch (error) { if (error.status === 404) notFound.value = true; else errorMsg.value = errorText(error) }
  finally { loading.value = false }
}
function changeQty(delta) { const next = quantity.value + delta; if (next >= 1 && next <= 99) quantity.value = next }
function onAddToCart() { if (!dish.value?.isAvailable) return; addItem(dish.value, quantity.value); addedTip.value = '已加入购物车 ×' + quantity.value; clearTimeout(tipTimer); tipTimer = setTimeout(() => { addedTip.value = '' }, 2000) }
function goBack() { if (window.history.length > 1) router.back(); else router.push('/') }
watch(() => route.params.id, loadDetail)
onMounted(loadDetail); onBeforeUnmount(() => clearTimeout(tipTimer))
</script>
<template>
  <div class="detail-page"><div class="detail-container">
    <div class="detail-crumb"><button class="crumb-btn" @click="goBack">← 返回</button><router-link to="/" class="crumb-link">首页</router-link><span class="crumb-sep">/</span><span class="crumb-current">菜品详情</span></div>
    <div v-if="loading" class="state-tip">菜品详情加载中…</div>
    <div v-else-if="notFound" class="state-tip error"><p class="state-emoji">😵</p><p>菜品不存在</p><button class="back-btn" @click="router.push('/')">返回首页</button></div>
    <div v-else-if="errorMsg" class="state-tip error"><p class="state-emoji">⚠️</p><p>菜品详情加载失败：{{ errorMsg }}</p><div class="error-actions"><button class="back-btn" @click="loadDetail">重试</button><button class="ghost-btn" @click="router.push('/')">返回首页</button></div></div>
    <div v-else-if="dish" class="detail-card">
      <div class="detail-thumb" :style="{ background: dish.color }"><img v-if="dish.image" :src="dish.image" class="detail-photo" :alt="dish.name" /><span v-else class="detail-emoji" aria-hidden="true">{{ dish.emoji }}</span></div>
      <div class="detail-info"><h1 class="detail-name">{{ dish.name }}</h1>
        <div class="detail-tags"><span v-if="dish.categoryName" class="tag tag-cat">{{ dish.categoryName }}</span><span v-for="tag in dish.tags" :key="tag" class="tag">{{ tag }}</span></div>
        <div class="detail-price-row"><span class="detail-price">¥{{ Number(dish.price).toFixed(2) }}</span></div>
        <div class="detail-meta"><span :class="dish.isAvailable ? 'detail-on' : 'detail-rating'">{{ dish.isAvailable ? '在售' : '已下架' }}</span></div>
        <p class="detail-desc">{{ dish.description || '暂无菜品描述' }}</p>
        <div class="detail-buy"><div class="qty-stepper" role="group" aria-label="数量选择"><button type="button" :disabled="quantity <= 1 || !dish.isAvailable" @click="changeQty(-1)">−</button><span class="qty-num">{{ quantity }}</span><button type="button" :disabled="quantity >= 99 || !dish.isAvailable" @click="changeQty(1)">＋</button></div><button class="detail-add-btn" :disabled="!dish.isAvailable" @click="onAddToCart">{{ dish.isAvailable ? '加入购物车' : '暂不可购买' }}</button><span v-if="addedTip" class="add-tip">{{ addedTip }}</span></div>
        <p v-if="STATIC_DEMO" class="detail-mock-note">当前为只读快照展示：可加入本机预览购物车，但不会提交订单，也不连接线上数据库。</p><p v-else class="detail-mock-note">价格由 Django 数据库读取；结算时由后端重新计算并保存价格快照。</p>
      </div>
    </div>
  </div></div>
</template>
<style scoped>.detail-photo{width:100%;height:100%;object-fit:cover}.detail-add-btn:disabled{opacity:.55;cursor:not-allowed}</style>
