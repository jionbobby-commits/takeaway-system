<script setup>
import { ref, reactive, onMounted } from 'vue'
import { errorText } from '@/api/request'
import { listCategories, listDishes, createCategory, updateCategory, deleteCategory } from '@/api/adminCatalog'

const loading = ref(false)
const saving = ref(false)
const list = ref([])
const dishCountMap = ref({})
const msg = ref({ type: '', text: '' })
const showModal = ref(false)
const editingId = ref(null)
const form = reactive({ name: '', sort_order: 1 })

async function allDishes() {
  const rows = []
  for (let page = 1; page <= 1000; page++) {
    const data = await listDishes({ page, pageSize: 100 })
    rows.push(...data.list)
    if (!data.list.length || rows.length >= data.total) break
  }
  return rows
}
async function load() {
  loading.value = true
  try {
    const [cats, dishes] = await Promise.all([listCategories(), allDishes()])
    list.value = cats
    const map = {}
    for (const d of dishes) if (d.categoryId != null) map[d.categoryId] = (map[d.categoryId] || 0) + 1
    dishCountMap.value = map
  } catch (err) {
    msg.value = { type: 'error', text: errorText(err) }
  } finally { loading.value = false }
}
function openCreate() {
  editingId.value = null
  msg.value = { type: '', text: '' }
  form.name = ''
  form.sort_order = list.value.length + 1
  showModal.value = true
}
function openEdit(cat) {
  editingId.value = cat.id
  msg.value = { type: '', text: '' }
  form.name = cat.name
  form.sort_order = cat.sort_order ?? 0
  showModal.value = true
}
function closeModal() { if (!saving.value) showModal.value = false }
async function save() {
  msg.value = { type: '', text: '' }
  const name = form.name.trim()
  const sort = Number(form.sort_order)
  if (!name) { msg.value = { type: 'error', text: '请填写分类名称' }; return }
  if (!Number.isInteger(sort) || sort < 0 || sort > 1000000) { msg.value = { type: 'error', text: '排序必须是 0 到 1000000 的整数' }; return }
  saving.value = true
  try {
    const payload = { name, sort_order: sort }
    if (editingId.value) {
      await updateCategory(editingId.value, payload)
      msg.value = { type: 'success', text: '分类已更新，已保存到 Django 数据库' }
    } else {
      await createCategory(payload)
      msg.value = { type: 'success', text: '分类已新增，已保存到 Django 数据库' }
    }
    showModal.value = false
    await load()
  } catch (err) {
    msg.value = { type: 'error', text: errorText(err) }
  } finally { saving.value = false }
}
async function remove(cat) {
  if (!window.confirm('确定删除分类「' + cat.name + '」吗？该分类下菜品会变为未分类，菜品不会被删除。')) return
  msg.value = { type: '', text: '' }
  try {
    await deleteCategory(cat.id)
    msg.value = { type: 'success', text: '已删除分类「' + cat.name + '」，原菜品保留并变为未分类' }
    await load()
  } catch (err) { msg.value = { type: 'error', text: errorText(err) } }
}
onMounted(load)
</script>

<template>
  <div class="crud-page">
    <div class="crud-toolbar">
      <div class="crud-filters">
        <span class="crud-toolbar-tip">共 {{ list.length }} 个分类 · 数据来自 Django 后端，菜品数按当前全部菜品统计</span>
      </div>
      <button class="admin-btn-primary" @click="openCreate">＋ 新增分类</button>
    </div>
    <div v-if="msg.text" :class="['crud-msg', msg.type]" role="alert">{{ msg.text }}</div>
    <div class="crud-table-wrap">
      <table class="crud-table">
        <thead><tr><th>分类</th><th>排序值</th><th>菜品数</th><th>操作</th></tr></thead>
        <tbody>
          <tr v-if="loading"><td colspan="4" class="crud-empty">加载中…</td></tr>
          <tr v-else-if="list.length === 0"><td colspan="4" class="crud-empty">暂无分类，点击右上角新增</td></tr>
          <tr v-for="cat in list" :key="cat.id">
            <td><div class="crud-dish-cell"><span class="crud-dish-thumb crud-cat-thumb">{{ cat.emoji || '🍱' }}</span><span class="crud-dish-name">{{ cat.name }}</span></div></td>
            <td>{{ cat.sort_order }}</td>
            <td>{{ dishCountMap[cat.id] || 0 }} 道</td>
            <td><div class="crud-row-actions">
              <button class="btn-sm btn-edit" @click="openEdit(cat)">编辑</button>
              <button class="btn-sm btn-delete" @click="remove(cat)">删除</button>
            </div></td>
          </tr>
        </tbody>
      </table>
    </div>
    <p class="crud-mock-note">可编辑字段只有分类名称与排序值。删除分类后，关联菜品的分类会被置空（保留菜品）；请先在菜品管理中重新选择分类。小程序后续新增的“启用/禁用”需求尚未建模型，不在本页提供假开关。</p>
    <div v-if="showModal" class="modal-mask" @click.self="closeModal">
      <div class="modal-card crud-modal" role="dialog" aria-modal="true">
        <h3>{{ editingId ? '编辑分类' : '新增分类' }}</h3>
        <div class="crud-form-grid">
          <label class="modal-field"><span>分类名称 *</span><input v-model="form.name" type="text" maxlength="50" placeholder="如：汉堡炸鸡" :disabled="saving" /></label>
          <label class="modal-field"><span>排序值（越小越靠前）</span><input v-model.number="form.sort_order" type="number" min="0" max="1000000" step="1" :disabled="saving" /></label>
        </div>
        <div class="modal-actions">
          <button class="admin-btn-ghost" :disabled="saving" @click="closeModal">取消</button>
          <button class="admin-btn-primary" :disabled="saving" @click="save">{{ saving ? '保存中…' : '保存' }}</button>
        </div>
      </div>
    </div>
  </div>
</template>
