<script setup>
import { useRouter } from 'vue-router'
const props = defineProps({ dish: { type: Object, required: true } })
const emit = defineEmits(['add'])
const router = useRouter()
function goDetail() { router.push({ name: 'dish-detail', params: { id: props.dish.id } }) }
</script>
<template>
  <article class="dish-card" role="button" tabindex="0" :aria-label="'查看 ' + props.dish.name + ' 详情'" @click="goDetail" @keydown.enter="goDetail">
    <div class="dish-thumb" :style="{ background: props.dish.color || '#ffe3d3' }">
      <img v-if="props.dish.image" :src="props.dish.image" class="dish-photo" :alt="props.dish.name" />
      <span v-else class="dish-emoji" aria-hidden="true">{{ props.dish.emoji || '🍽️' }}</span>
      <span v-if="!props.dish.isAvailable" class="dish-badge">已下架</span>
    </div>
    <div class="dish-info">
      <h3 class="dish-name">{{ props.dish.name }}</h3>
      <p class="dish-desc">{{ props.dish.description || '暂无菜品描述' }}</p>
      <div v-if="props.dish.tags?.length" class="dish-meta"><span v-for="tag in props.dish.tags" :key="tag" class="dish-sales">{{ tag }}</span></div>
      <div class="dish-bottom">
        <div class="dish-price"><span class="price-now">¥{{ Number(props.dish.price).toFixed(2) }}</span></div>
        <button class="add-btn" :disabled="!props.dish.isAvailable" @click.stop="emit('add', props.dish)">{{ props.dish.isAvailable ? '加入购物车' : '暂不可购买' }}</button>
      </div>
    </div>
  </article>
</template>
<style scoped>.dish-card { cursor: pointer; }.dish-photo { width: 100%; height: 100%; object-fit: cover; }.add-btn:disabled { opacity: .55; cursor: not-allowed; }</style>
