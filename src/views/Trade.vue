<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { Van } from '@element-plus/icons-vue'
import * as echarts from 'echarts'
import { ElMessage } from 'element-plus'
import { createTradeOrder, getTradeOrders, updateTradeOrderStatus } from '@/api/trades'
import { getProducts } from '@/api/products'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()

const dialogVisible = ref(false)
const logisticsChartRef = ref(null)
let logisticChart = null
const loading = ref(false)
const creating = ref(false)
const tableData = ref([])
const productOptions = ref([])

const isBuyer = computed(() => userStore.role === 'buyer')
const isCooperative = computed(() => userStore.role === 'cooperative')

const orderForm = reactive({
  product_id: null,
  quantity: 1000,
  remark: ''
})

const selectedProduct = computed(() => {
  return productOptions.value.find((p) => p.id === orderForm.product_id)
})

const roleTitle = computed(() => {
  if (isBuyer.value) return '采购商视角：创建采购订单'
  if (isCooperative.value) return '合作社视角：处理销售订单'
  return '管理员视角：查看全部订单'
})

const fetchOrders = async () => {
  loading.value = true
  try {
    const res = await getTradeOrders()
    const orders = Array.isArray(res) ? res : (res.results || [])
    tableData.value = orders.map(order => ({
      id: order.id,
      buyer: order.buyer_name || order.buyer,
      seller: order.seller_name || order.seller,
      product: order.product_name || order.product,
      quantity: order.quantity,
      price: order.price,
      total_amount: order.total_amount,
      status: order.status,
      created_at: order.created_at
    }))
  } catch (error) {
    tableData.value = []
    ElMessage.error('获取订单失败')
  } finally {
    loading.value = false
  }
}

const fetchProductsForBuyer = async () => {
  if (!isBuyer.value) return
  try {
    const products = await getProducts()
    productOptions.value = (products || []).map((p) => ({
      ...p,
      disabled: !p.owner,
      owner_name: p.owner_name || '未绑定合作社'
    }))

    const availableCount = productOptions.value.filter((p) => !p.disabled).length
    if (availableCount === 0) {
      ElMessage.info('暂无可下单产品，请先让合作社账号发布产品')
    }
  } catch {
    productOptions.value = []
  }
}

const createOrder = async () => {
  if (!selectedProduct.value) {
    ElMessage.warning('请选择产品')
    return
  }
  if (!selectedProduct.value.owner) {
    ElMessage.warning('该产品未绑定合作社，暂不可下单')
    return
  }
  if (orderForm.quantity <= 0) {
    ElMessage.warning('采购数量必须大于0')
    return
  }

  creating.value = true
  try {
    await createTradeOrder({
      product: selectedProduct.value.id,
      seller: selectedProduct.value.owner,
      quantity: orderForm.quantity,
      price: selectedProduct.value.current_price,
      remark: orderForm.remark
    })
    ElMessage.success('下单成功')
    orderForm.product_id = null
    orderForm.quantity = 1000
    orderForm.remark = ''
    fetchOrders()
  } catch (error) {
    const data = error.response?.data
    const msg = data?.error || (typeof data === 'object' ? Object.values(data).flat().join('；') : null) || '下单失败'
    ElMessage.error(msg)
  } finally {
    creating.value = false
  }
}

const updateStatus = async (row, status) => {
  try {
    await updateTradeOrderStatus(row.id, status)
    ElMessage.success('状态更新成功')
    fetchOrders()
  } catch (error) {
    ElMessage.error(error.response?.data?.error || '状态更新失败')
  }
}

const showLogistics = async (row) => {
  dialogVisible.value = true
  setTimeout(() => initLogisticChart(row), 200)
}

const initLogisticChart = (row) => {
  if (!logisticsChartRef.value) return
  if (logisticChart) logisticChart.dispose()

  logisticChart = echarts.init(logisticsChartRef.value, 'dark')

  logisticChart.setOption({
    title: { text: `物流链路可视化 - 订单 #${row.id}`, left: 'center', textStyle: { color: '#fff'} },
    xAxis: { show: false, min: 0, max: 100 },
    yAxis: { show: false, min: 0, max: 10 },
    series: [
      {
        type: 'graph',
        layout: 'none',
        symbolSize: 40,
        label: { show: true, position: 'bottom', color: '#fff' },
        edgeSymbol: ['circle', 'arrow'],
        edgeSymbolSize: [4, 15],
        lineStyle: { width: 4, color: '#409EFF', curveness: 0.2 },
        data: [
          { name: '合作社仓库', x: 10, y: 5, itemStyle: { color: '#67C23A' } },
          { name: '中转站', x: 50, y: 5, itemStyle: { color: '#E6A23C' } },
          { name: '采购商收货点', x: 90, y: 5, itemStyle: { color: '#409EFF' } }
        ],
        links: [
          { source: '合作社仓库', target: '中转站', label: { show: true, formatter: '冷链干线' } },
          { source: '中转站', target: '采购商收货点', label: { show: true, formatter: '同城配送' } }
        ]
      }
    ]
  })
}

const statusTag = (status) => {
  const map = {
    pending: 'warning',
    confirmed: 'success',
    shipping: 'primary',
    completed: 'success',
    cancelled: 'info'
  }
  return map[status] || 'info'
}

const statusText = (status) => {
  const map = {
    pending: '待确认',
    confirmed: '已确认',
    shipping: '配送中',
    completed: '已完成',
    cancelled: '已取消'
  }
  return map[status] || status
}

onMounted(() => {
  fetchOrders()
  fetchProductsForBuyer()
})
</script>

<template>
  <div class="trade-page">
    <div class="title-row">
      <h2 class="text-2xl font-bold">B2B 大宗撮合交易中心</h2>
      <el-tag type="info">{{ roleTitle }}</el-tag>
    </div>

    <div v-if="isBuyer" class="order-create-panel">
      <el-card shadow="never" class="glass-card">
        <template #header>
          <div class="card-header">新建采购订单</div>
        </template>
        <div class="form-row">
          <el-select v-model="orderForm.product_id" placeholder="选择产品" style="width: 280px;">
            <el-option
              v-for="item in productOptions"
              :key="item.id"
              :label="`${item.name} | ${item.region} | ¥${item.current_price} | 卖方:${item.owner_name}`"
              :value="item.id"
              :disabled="item.disabled"
            />
          </el-select>
          <el-input-number v-model="orderForm.quantity" :min="1" :step="100" />
          <el-input v-model="orderForm.remark" placeholder="备注（可选）" style="width: 260px;" />
          <el-button type="primary" :loading="creating" @click="createOrder">提交订单</el-button>
        </div>
        <div class="helper-tip">提示：只有“已绑定合作社”的产品可以下单；若下拉为空，请先用合作社账号在“数据管理”里新增产品。</div>
      </el-card>
    </div>

    <el-table :data="tableData" style="width: 100%" class="custom-table" :row-style="{ background: 'transparent' }" v-loading="loading">
      <el-table-column prop="id" label="订单号" width="90" />
      <el-table-column prop="buyer" label="采购方" width="150" />
      <el-table-column prop="seller" label="供应方" width="150" />
      <el-table-column prop="product" label="产品" width="140" />
      <el-table-column prop="quantity" label="数量(kg)" width="110" />
      <el-table-column prop="price" label="单价" width="100" />
      <el-table-column prop="total_amount" label="总额" width="120" />
      <el-table-column label="状态" width="110">
        <template #default="scope">
          <el-tag :type="statusTag(scope.row.status)" effect="dark">
            {{ statusText(scope.row.status) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="320" align="left">
        <template #default="scope">
          <el-button size="small" type="primary" :icon="Van" @click="showLogistics(scope.row)">查看物流</el-button>

          <template v-if="isCooperative">
            <el-button v-if="scope.row.status === 'pending'" size="small" type="success" @click="updateStatus(scope.row, 'confirmed')">接单</el-button>
            <el-button v-if="scope.row.status === 'confirmed'" size="small" type="warning" @click="updateStatus(scope.row, 'shipping')">发货</el-button>
          </template>

          <template v-if="isBuyer">
            <el-button v-if="scope.row.status === 'shipping'" size="small" type="success" @click="updateStatus(scope.row, 'completed')">确认收货</el-button>
          </template>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" title="智能物流路径规划" width="60%" class="glass-dialog">
      <div ref="logisticsChartRef" style="width: 100%; height: 300px;"></div>
    </el-dialog>
  </div>
</template>

<style lang="scss">
.trade-page { padding: 20px; }
.title-row { display:flex; justify-content:space-between; align-items:center; margin-bottom: 16px; }
.order-create-panel { margin-bottom: 16px; }
.form-row { display:flex; gap: 12px; align-items:center; flex-wrap: wrap; }
.card-header { color: #e6e6e6; font-weight: 600; }
.helper-tip { margin-top: 10px; color: #9fb0cc; font-size: 12px; }
.glass-card { background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.08); }

.custom-table {
  --el-table-bg-color: transparent !important;
  --el-table-tr-bg-color: transparent !important;
  --el-table-header-bg-color: rgba(64, 158, 255, 0.1) !important;
  --el-table-border-color: rgba(255, 255, 255, 0.1) !important;
  --el-table-text-color: #eee !important;
  --el-table-header-text-color: #409EFF !important;
  background: transparent !important;

  th.el-table__cell { background-color: rgba(255, 255, 255, 0.05) !important; }
}

.glass-dialog {
  background: rgba(20, 22, 31, 0.95) !important;
  border: 1px solid #409EFF;
  .el-dialog__title { color: #fff; }
}

.text-2xl { font-size: 1.5rem; }
.font-bold { font-weight: bold; }
</style>
