<script setup>
// 菜品卡片：图片占位（CSS 渐变 + emoji，离线可用、不会裂图）、名称、价格、加购按钮
const props = defineProps({
  dish: { type: Object, required: true }
})
const emit = defineEmits(['add'])

function formatPrice(value) {
  return Number(value).toFixed(2)
}
</script>

<template>
  <article class="dish-card">
    <div class="dish-thumb" :style="{ background: props.dish.color || '#ffe3d3' }">
      <span class="dish-emoji" aria-hidden="true">{{ props.dish.emoji || '🍽️' }}</span>
      <span v-if="props.dish.isHot" class="dish-badge">热销</span>
    </div>

    <div class="dish-info">
      <h3 class="dish-name">{{ props.dish.name }}</h3>
      <p class="dish-desc">{{ props.dish.description }}</p>

      <div class="dish-meta">
        <span class="dish-sales">月售 {{ props.dish.sales }}</span>
        <span class="dish-rating">★ {{ props.dish.rating }}</span>
      </div>

      <div class="dish-bottom">
        <div class="dish-price">
          <span class="price-now">¥{{ formatPrice(props.dish.price) }}</span>
          <span v-if="props.dish.originalPrice" class="price-old">
            ¥{{ formatPrice(props.dish.originalPrice) }}
          </span>
        </div>
        <button class="add-btn" @click="emit('add', props.dish)">加入购物车</button>
      </div>
    </div>
  </article>
</template>
