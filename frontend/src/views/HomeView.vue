<script setup>
import { ref, computed, onMounted } from 'vue'
import TopNav from '@/components/TopNav.vue'
import CategoryBar from '@/components/CategoryBar.vue'
import DishCard from '@/components/DishCard.vue'
import { getCategories, getDishList } from '@/api/dish'
import { useCart } from '@/composables/useCart'

// 首页初版：顶部导航 + 分类区域 + 菜品展示区域（卡片：名称 / 价格 / 图片占位）
const { addItem } = useCart()

const categories = ref([])
const dishes = ref([])
const loading = ref(true)
const errorMsg = ref('')

const keyword = ref('')
const activeCategory = ref(0)
const sort = ref('default') // default | sales | price_asc | price_desc

// 分类栏首项固定为“全部”
const categoryList = computed(() => [
  { id: 0, name: '全部', emoji: '✨' },
  ...categories.value
])

// 前端本地筛选（Mock 阶段）；对接 Django 后可改为把参数传给 getDishList 由后端筛选
const filteredDishes = computed(() => {
  let list = [...dishes.value]
  if (activeCategory.value) {
    list = list.filter((d) => d.categoryId === activeCategory.value)
  }
  const kw = keyword.value.trim()
  if (kw) {
    list = list.filter(
      (d) => d.name.includes(kw) || (d.description || '').includes(kw)
    )
  }
  if (sort.value === 'sales') {
    list.sort((a, b) => b.sales - a.sales)
  } else if (sort.value === 'price_asc') {
    list.sort((a, b) => a.price - b.price)
  } else if (sort.value === 'price_desc') {
    list.sort((a, b) => b.price - a.price)
  }
  return list
})

async function loadData() {
  loading.value = true
  errorMsg.value = ''
  try {
    // 并行请求分类与菜品列表；Mock 模式下返回本地数据
    const [cats, dishRes] = await Promise.all([
      getCategories(),
      getDishList({ pageSize: 100 })
    ])
    categories.value = cats || []
    // 兼容 { list } 分页结构与直接数组两种返回
    dishes.value = dishRes?.list || dishRes || []
  } catch (err) {
    console.error('[HomeView] 首页数据加载失败：', err)
    errorMsg.value =
      '菜品数据加载失败。当前为 Mock 模式（VITE_USE_MOCK=true）；若已关闭 Mock，请确认 Django 后端已启动且接口可访问。'
  } finally {
    loading.value = false
  }
}

function onAddToCart(dish) {
  // 本地购物车演示（localStorage 持久化）
  addItem(dish)
  // TODO(对接 Django)：登录后在此调用 src/api/cart.js 的 addToCart(dish.id, 1)
}

function selectCategory(id) {
  activeCategory.value = id
}

onMounted(loadData)
</script>

<template>
  <div class="home-page">
    <TopNav v-model:keyword="keyword" />

    <main class="page-main">
      <!-- 活动横幅（纯 CSS 渐变 + emoji 占位，后续可替换为后端 banner 接口/图片） -->
      <section class="hero">
        <div class="hero-text">
          <h1>美味外卖，送到家</h1>
          <p>首页初版 · 真实菜品名称演示数据 · 当前为本地 Mock，尚未与 Django 联调</p>
        </div>
        <div class="hero-emoji" aria-hidden="true">🍱</div>
      </section>

      <!-- 菜品分类区域 -->
      <CategoryBar
        :categories="categoryList"
        :active-id="activeCategory"
        @select="selectCategory"
      />

      <!-- 菜品展示区域 -->
      <section class="dish-section">
        <div class="section-head">
          <h2>菜品展示</h2>
          <div class="sort-bar" role="group" aria-label="排序方式">
            <button :class="{ active: sort === 'default' }" @click="sort = 'default'">
              综合
            </button>
            <button :class="{ active: sort === 'sales' }" @click="sort = 'sales'">
              销量
            </button>
            <button :class="{ active: sort === 'price_asc' }" @click="sort = 'price_asc'">
              价格↑
            </button>
            <button :class="{ active: sort === 'price_desc' }" @click="sort = 'price_desc'">
              价格↓
            </button>
          </div>
        </div>

        <div v-if="loading" class="state-tip">菜品加载中…</div>
        <div v-else-if="errorMsg" class="state-tip error">{{ errorMsg }}</div>
        <div v-else-if="filteredDishes.length === 0" class="state-tip">
          没有找到相关菜品，换个关键词或分类试试～
        </div>

        <div v-else class="dish-grid">
          <DishCard
            v-for="dish in filteredDishes"
            :key="dish.id"
            :dish="dish"
            @add="onAddToCart"
          />
        </div>
      </section>
    </main>

    <footer class="page-footer">
      外卖点餐系统 · 前端首页初版（Vue3 + Vite + Vue Router + Axios，数据为本地 Mock）
    </footer>
  </div>
</template>
