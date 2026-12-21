<script setup>
// 菜品分类区域：分类按钮横向排列，点击向父组件抛出分类 ID
defineProps({
  categories: { type: Array, default: () => [] },
  activeId: { type: [Number, String], default: 0 }
})
const emit = defineEmits(['select'])
</script>

<template>
  <section class="category-bar" aria-label="菜品分类">
    <button
      v-for="category in categories"
      :key="category.id"
      class="category-item"
      :class="{ active: category.id === activeId }"
      @click="emit('select', category.id)"
    >
      <span class="category-emoji" aria-hidden="true">{{ category.emoji }}</span>
      <span class="category-name">{{ category.name }}</span>
    </button>
  </section>
</template>
