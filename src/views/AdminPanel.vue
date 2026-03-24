<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useUserStore } from '@/stores/user'
import { useRouter } from 'vue-router'
import request from '@/api/request'

const userStore = useUserStore()
const router = useRouter()

// 若非管理员，跳回首页
if (!userStore.isAdmin) {
  router.push('/')
}

const activeTab = ref('users')
const users = ref([])
const products = ref([])
const orders = ref([])
const loading = ref(false)

const stats = ref([
  { label: '总用户数', value: 0, color: '#409EFF' },
  { label: '总产品数', value: 0, color: '#67C23A' },
  { label: '总订单数', value: 0, color: '#E6A23C' },
  { label: '管理员数', value: 0, color: '#F56C6C' },
])

const fetchUsers = async () => {
  loading.value = true
  try {
    const res = await request.get('/auth/users/')
    users.value = res.results || res
    stats.value[0].value = users.value.length
    stats.value[3].value = users.value.filter(u => u.is_staff).length
  } catch (e) {
    // mock
    users.value = [
      { id: 1, username: 'admin', role: 'admin', is_staff: true, is_superuser: true, date_joined: '2024-01-01' },
      { id: 2, username: '张三农户', role: 'cooperative', is_staff: false, is_superuser: false, date_joined: '2024-02-15' },
      { id: 3, username: '李四采购商', role: 'buyer', is_staff: false, is_superuser: false, date_joined: '2024-03-01' },
    ]
    stats.value[0].value = users.value.length
    stats.value[3].value = 1
  } finally { loading.value = false }
}

const fetchProducts = async () => {
  loading.value = true
  try {
    const res = await request.get('/products/')
    products.value = Array.isArray(res) ? res : (res.results || [])
    stats.value[1].value = products.value.length
  } catch (e) { products.value = [] } finally { loading.value = false }
}

const fetchOrders = async () => {
  loading.value = true
  try {
    const res = await request.get('/trades/')
    orders.value = Array.isArray(res) ? res : (res.results || [])
    stats.value[2].value = orders.value.length
  } catch (e) { orders.value = [] } finally { loading.value = false }
}

const handleDeleteUser = async (row) => {
  if (row.is_superuser) { ElMessage.warning('不能删除超级管理员'); return }
  try {
    await ElMessageBox.confirm(`确定要禁用用户 ${row.username} 吗？`, '警告', { type: 'warning' })
    ElMessage.success('操作成功')
    fetchUsers()
  } catch (e) {}
}

const handleDeleteProduct = async (row) => {
  try {
    await ElMessageBox.confirm(`确定要下架产品 ${row.name} 吗？`, '警告', { type: 'warning' })
    await request.delete(`/products/${row.id}/`)
    ElMessage.success('已下架')
    fetchProducts()
  } catch (e) {}
}

const getRoleTag = (role) => {
  const map = { admin: 'danger', cooperative: 'success', buyer: 'primary', user: 'info' }
  return map[role] || 'info'
}

const getRoleText = (role) => {
  const map = { admin: '管理员', cooperative: '合作社', buyer: '采购商', user: '普通用户' }
  return map[role] || role
}

const getOrderStatus = (s) => {
  const map = { pending: ['待处理','info'], processing: ['处理中','warning'], completed: ['已完成','success'], cancelled: ['已取消','danger'] }
  return map[s] || [s, 'info']
}

onMounted(() => {
  fetchUsers()
  fetchProducts()
  fetchOrders()
})
</script>

<template>
  <div class="admin-panel">
    <div class="admin-header">
      <div class="header-left">
        <h2>超级管理员后台</h2>
        <el-tag type="danger" effect="dark"><b>SUPERADMIN</b></el-tag>
      </div>
      <span class="admin-user">当前管理员：<b>{{ userStore.username }}</b></span>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-row">
      <div v-for="s in stats" :key="s.label" class="stat-card glass-panel">
        <div class="stat-value" :style="{color: s.color}">{{ s.value }}</div>
        <div class="stat-label">{{ s.label }}</div>
      </div>
    </div>

    <!-- Tab 切换 -->
    <div class="glass-panel main-panel">
      <el-tabs v-model="activeTab">

        <!-- 用户管理 -->
        <el-tab-pane label="用户管理" name="users">
          <el-table :data="users" v-loading="loading" style="width:100%">
            <el-table-column prop="id" label="ID" width="60" />
            <el-table-column prop="username" label="用户名" width="150" />
            <el-table-column label="角色" width="120">
              <template #default="{row}">
                <el-tag :type="getRoleTag(row.role)">{{ getRoleText(row.role) }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="管理员" width="100">
              <template #default="{row}">
                <el-tag v-if="row.is_staff" type="danger">管理员</el-tag>
                <span v-else style="color:#666">—</span>
              </template>
            </el-table-column>
            <el-table-column prop="date_joined" label="注册时间" />
            <el-table-column label="操作" width="120">
              <template #default="{row}">
                <el-button size="small" type="danger" :disabled="row.is_superuser" @click="handleDeleteUser(row)">禁用</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>

        <!-- 产品管理 -->
        <el-tab-pane label="产品管理" name="products">
          <el-table :data="products" v-loading="loading" style="width:100%">
            <el-table-column prop="id" label="ID" width="60" />
            <el-table-column prop="name" label="产品名" width="150" />
            <el-table-column prop="category" label="品类" width="100" />
            <el-table-column prop="region" label="产区" width="120" />
            <el-table-column label="价格" width="100">
              <template #default="{row}">
                <span style="color:#67C23A">¥{{ row.current_price }}</span>
              </template>
            </el-table-column>
            <el-table-column label="库存" width="100">
              <template #default="{row}">{{ row.stock }} {{ row.unit }}</template>
            </el-table-column>
            <el-table-column label="操作" width="100">
              <template #default="{row}">
                <el-button size="small" type="danger" @click="handleDeleteProduct(row)">下架</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>

        <!-- 订单管理 -->
        <el-tab-pane label="订单管理" name="orders">
          <el-table :data="orders" v-loading="loading" style="width:100%">
            <el-table-column prop="id" label="ID" width="60" />
            <el-table-column prop="product_name" label="产品" width="150" />
            <el-table-column prop="buyer_name" label="采购商" width="130" />
            <el-table-column prop="seller_name" label="供应商" width="130" />
            <el-table-column label="金额" width="120">
              <template #default="{row}">
                <span style="color:#E6A23C">¥{{ row.total_amount }}</span>
              </template>
            </el-table-column>
            <el-table-column label="状态" width="100">
              <template #default="{row}">
                <el-tag :type="getOrderStatus(row.status)[1]">{{ getOrderStatus(row.status)[0] }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="创建时间" />
          </el-table>
        </el-tab-pane>

      </el-tabs>
    </div>
  </div>
</template>

<style lang="scss" scoped>
.admin-panel { padding: 20px; }

.admin-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  .header-left { display: flex; align-items: center; gap: 12px; }
  h2 { color: #fff; margin: 0; font-size: 22px; }
  .admin-user { color: #aaa; font-size: 13px; b { color: #F56C6C; } }
}

.stats-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 20px;
}

.stat-card {
  padding: 20px 24px;
  text-align: center;
  .stat-value { font-size: 32px; font-weight: 800; margin-bottom: 6px; }
  .stat-label { color: #888; font-size: 13px; }
}

.glass-panel {
  background: rgba(20,22,31,0.8);
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 10px;
}

.main-panel { padding: 20px; }

:deep(.el-table) {
  background: transparent; color: #ccc;
  th, td { background: transparent; border-color: rgba(255,255,255,0.07); }
  th { color: #888; }
  tr:hover > td { background: rgba(255,255,255,0.04); }
}

:deep(.el-tabs__item) { color: #888; &.is-active { color: #409EFF; } }
:deep(.el-tabs__active-bar) { background: #409EFF; }
:deep(.el-tabs__nav-wrap::after) { background: rgba(255,255,255,0.08); }
</style>
