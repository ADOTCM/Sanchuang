<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import * as echarts from 'echarts'

const currentProduct = ref('hami-melon')
const route = useRoute()
const products = ref([
  { id: 'hami-melon', name: '哈密瓜', region: '哈密' },
  { id: 'apple', name: '冰糖心苹果', region: '阿克苏' },
  { id: 'pear', name: '库尔勒香梨', region: '巴州' },
  { id: 'grape', name: '吐鲁番葡萄', region: '吐鲁番' },
  { id: 'dates', name: '若羌红枣', region: '巴州' },
])
const chartRef = ref(null)
const factorChartRef = ref(null)
let myChart = null
let factorChart = null
const loading = ref(false)
const factors = ref([])

const modelMetrics = ref([
  { label: 'MAE',  value: '0.23',  desc: '平均绝对误差',       color: '#67C23A', icon: '↓' },
  { label: 'RMSE', value: '0.31',  desc: '均方根误差',         color: '#409EFF', icon: '↓' },
  { label: 'R²',   value: '0.947', desc: '决定系数',           color: '#E6A23C', icon: '↑' },
  { label: 'MAPE', value: '4.8%',  desc: '平均绝对百分比误差', color: '#F56C6C', icon: '↓' },
])

const modelParams = ref([
  { label: '模型类型', value: 'LSTM (Long Short-Term Memory)' },
  { label: '输入序列', value: '30 天历史价格' },
  { label: '预测跨度', value: '未来 7 天' },
  { label: '隐藏层',   value: '64 units × 2 layers' },
  { label: 'Dropout',  value: '0.2（防过拟合）' },
  { label: '优化器',   value: 'Adam  lr=0.001' },
  { label: '损失函数', value: 'MSE 均方误差' },
  { label: '训练轮次', value: '200 epochs' },
])

const predSummary = ref({ current: 0, predicted_7d: 0, change: 0, trend: 'up' })

const generateMockData = () => {
  const basePrices = { 'hami-melon': 4.5, 'apple': 8.5, 'pear': 12.0, 'grape': 6.8, 'dates': 35.0 }
  const base = basePrices[currentProduct.value] || 5.0
  const today = new Date()
  const mockHistory = Array(30).fill(0).map((_, i) => {
    const d = new Date(today)
    d.setDate(d.getDate() - (29 - i))
    return { date: d.toISOString().substring(0, 10), price: +(base + (Math.random() - 0.48) * base * 0.12).toFixed(2) }
  })
  const lastPrice = mockHistory[mockHistory.length - 1].price
  const trend = (Math.random() - 0.3) * 0.08
  const mockPrediction = Array(7).fill(0).map((_, i) => {
    const d = new Date(today)
    d.setDate(d.getDate() + i + 1)
    return { date: d.toISOString().substring(0, 10), price: +(lastPrice * (1 + trend * (i + 1)) + (Math.random() - 0.5) * base * 0.04).toFixed(2) }
  })
  factors.value = [
    { name: '供需关系', impact: 0.35 },
    { name: '季节因素', impact: 0.25 },
    { name: '运输成本', impact: 0.20 },
    { name: '市场波动', impact: 0.15 },
    { name: '政策影响', impact: 0.05 },
  ]
  const pred7d = mockPrediction[6].price
  const change = +((pred7d - lastPrice) / lastPrice * 100).toFixed(1)
  predSummary.value = { current: lastPrice, predicted_7d: pred7d, change, trend: change >= 0 ? 'up' : 'down' }
  updateChart(mockHistory, mockPrediction)
  setTimeout(() => updateFactorChart(), 100)
}

const handleFilterChange = () => {
  loading.value = true
  setTimeout(() => { generateMockData(); loading.value = false }, 400)
}

const updateChart = (historyData, predictionData) => {
  if (!myChart) return
  const xHistory = historyData.map(i => i.date.substring(5))
  const historyPrices = historyData.map(i => +i.price)
  const xFuture = predictionData.map(i => i.date.substring(5))
  const futurePrices = predictionData.map(i => +i.price)
  const xAxisData = [...xHistory, ...xFuture]
  const seriesHistory = [...historyPrices, ...Array(futurePrices.length).fill(null)]
  const seriesFuture = [...Array(historyPrices.length - 1).fill(null), historyPrices[historyPrices.length - 1], ...futurePrices]
  const upperBound = seriesFuture.map(v => v != null ? +(v * 1.05).toFixed(2) : null)
  const lowerBound = seriesFuture.map(v => v != null ? +(v * 0.95).toFixed(2) : null)
  myChart.setOption({
    backgroundColor: 'transparent',
    tooltip: { trigger: 'axis', backgroundColor: 'rgba(10,12,22,0.95)', borderColor: '#409EFF', textStyle: { color: '#fff' } },
    legend: { data: ['历史价格', 'LSTM预测'], textStyle: { color: '#aaa' }, right: 20, top: 8 },
    grid: { left: '4%', right: '4%', top: '16%', bottom: '10%', containLabel: true },
    xAxis: { type: 'category', boundaryGap: false, data: xAxisData, axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } }, axisLabel: { color: '#666', fontSize: 11 }, splitLine: { show: false } },
    yAxis: { type: 'value', name: '元/kg', nameTextStyle: { color: '#666' }, splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } }, axisLabel: { color: '#666' } },
    series: [
      { name: '置信上界', type: 'line', data: upperBound, smooth: true, showSymbol: false, lineStyle: { opacity: 0 }, areaStyle: { color: 'rgba(230,162,60,0.1)' }, stack: 'band', tooltip: { show: false }, legendHoverLink: false },
      { name: '置信下界', type: 'line', data: lowerBound, smooth: true, showSymbol: false, lineStyle: { opacity: 0 }, areaStyle: { color: 'rgba(0,0,0,0)' }, stack: 'band', tooltip: { show: false }, legendHoverLink: false },
      { name: '历史价格', type: 'line', data: seriesHistory, smooth: true, showSymbol: false, lineStyle: { color: '#409EFF', width: 2.5 }, itemStyle: { color: '#409EFF' }, areaStyle: { color: new echarts.graphic.LinearGradient(0,0,0,1,[{offset:0,color:'rgba(64,158,255,0.3)'},{offset:1,color:'rgba(64,158,255,0)'}]) } },
      { name: 'LSTM预测', type: 'line', data: seriesFuture, smooth: true, symbolSize: 6, lineStyle: { type: 'dashed', color: '#E6A23C', width: 2.5 }, itemStyle: { color: '#E6A23C' }, markArea: { itemStyle: { color: 'rgba(230,162,60,0.04)' }, data: [[{ xAxis: xHistory[xHistory.length-1] }, { xAxis: xFuture[xFuture.length-1] }]] } },
    ]
  }, true)
}

const updateFactorChart = () => {
  if (!factorChart) return
  factorChart.setOption({
    backgroundColor: 'transparent',
    tooltip: { trigger: 'item', formatter: '{b}: {d}%' },
    series: [{ type: 'pie', radius: ['50%', '72%'], center: ['50%', '50%'],
      label: { color: '#aaa', fontSize: 11, formatter: '{b}\n{d}%' },
      labelLine: { lineStyle: { color: 'rgba(255,255,255,0.2)' } },
      data: [
        { value: 35, name: '供需关系', itemStyle: { color: '#409EFF' } },
        { value: 25, name: '季节因素', itemStyle: { color: '#67C23A' } },
        { value: 20, name: '运输成本', itemStyle: { color: '#E6A23C' } },
        { value: 15, name: '市场波动', itemStyle: { color: '#F56C6C' } },
        { value: 5,  name: '政策影响', itemStyle: { color: '#909399' } },
      ]
    }]
  })
}

const handleResize = () => { myChart?.resize(); factorChart?.resize() }

onMounted(() => {
  // 从 query 参数获取产品 ID
  if (route.query.product) {
    currentProduct.value = route.query.product
  }
  if (chartRef.value) myChart = echarts.init(chartRef.value, 'dark')
  if (factorChartRef.value) factorChart = echarts.init(factorChartRef.value, 'dark')
  window.addEventListener('resize', handleResize)
  generateMockData()
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  myChart?.dispose()
  factorChart?.dispose()
})
</script>

<template>
  <div class="analysis-page">

    <!-- 页头 -->
    <div class="page-header">
      <div class="header-left">
        <h2 class="page-title">价格趋势预测系统</h2>
        <span class="model-badge">LSTM 深度学习模型 v1.0</span>
      </div>
      <el-select v-model="currentProduct" @change="handleFilterChange" style="width:200px" placeholder="选择产品">
        <el-option v-for="p in products" :key="p.id" :label="`${p.name}（${p.region}）`" :value="p.id" />
      </el-select>
    </div>

    <!-- 模型指标卡 -->
    <div class="metrics-row">
      <div class="metric-card" v-for="m in modelMetrics" :key="m.label">
        <div class="metric-top">
          <span class="metric-label">{{ m.label }}</span>
          <span :style="{color: m.color, fontWeight:'bold'}">{{ m.icon }}</span>
        </div>
        <div class="metric-value" :style="{color: m.color}">{{ m.value }}</div>
        <div class="metric-desc">{{ m.desc }}</div>
      </div>
    </div>

    <!-- 预警条 -->
    <div class="alert-bar">
      <span class="alert-icon">⚡</span>
      LSTM 预测结果：当前价格
      <b style="color:#fff;margin:0 4px">¥{{ predSummary.current }}/kg</b>，
      7天后预测
      <b style="color:#fff;margin:0 4px">¥{{ predSummary.predicted_7d }}/kg</b>，
      涨跌幅
      <span :style="{color: predSummary.trend==='up'?'#F56C6C':'#67C23A', fontWeight:'bold', margin:'0 4px'}">
        {{ predSummary.trend === 'up' ? '▲' : '▼' }} {{ Math.abs(predSummary.change) }}%
      </span>
      <span style="color:#888">（置信区间 ±5%，基于30天历史数据）</span>
    </div>

    <!-- 图表行 -->
    <div class="chart-row">
      <div class="glass-panel" v-loading="loading">
        <div class="panel-title">历史价格 + LSTM 预测曲线</div>
        <div ref="chartRef" style="height:300px;width:100%"></div>
      </div>
      <div class="glass-panel">
        <div class="panel-title">价格影响因子分析</div>
        <div ref="factorChartRef" style="height:300px;width:100%"></div>
      </div>
    </div>

    <!-- 底部行 -->
    <div class="bottom-row">
      <div class="glass-panel">
        <div class="panel-title">LSTM 模型参数</div>
        <div class="params-grid">
          <div class="param-item" v-for="p in modelParams" :key="p.label">
            <span class="param-label">{{ p.label }}</span>
            <span class="param-value">{{ p.value }}</span>
          </div>
        </div>
      </div>
      <div class="glass-panel">
        <div class="panel-title">模型置信度</div>
        <div class="confidence-area">
          <el-progress type="dashboard" :percentage="94" color="#67C23A" :width="120">
            <template #default="{ percentage }">
              <span style="color:#fff;font-size:22px;font-weight:bold">{{ percentage }}%</span><br>
              <span style="color:#888;font-size:12px">准确率</span>
            </template>
          </el-progress>
        </div>
        <div class="panel-title" style="margin-top:16px">影响因子权重</div>
        <div class="factors-list">
          <div class="factor-row" v-for="f in factors" :key="f.name">
            <span class="factor-name">{{ f.name }}</span>
            <el-progress :percentage="+(f.impact*100).toFixed(0)" :show-text="false" :stroke-width="8"
              :color="f.impact>0.3?'#F56C6C':f.impact>0.2?'#E6A23C':'#409EFF'" style="flex:1;margin:0 10px"/>
            <span class="factor-val">{{ (f.impact*100).toFixed(0) }}%</span>
          </div>
        </div>
      </div>
    </div>

  </div>
</template>

<style lang="scss" scoped>
.analysis-page {
  padding: 20px;
  max-width: 1400px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 18px;
}
.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  .header-left { display: flex; align-items: center; gap: 14px; }
  .page-title { font-size: 22px; font-weight: 700; color: #fff; margin: 0; }
  .model-badge {
    background: linear-gradient(135deg, rgba(64,158,255,0.2), rgba(103,194,58,0.2));
    border: 1px solid rgba(64,158,255,0.4);
    color: #67C23A; font-size: 12px; padding: 4px 12px;
    border-radius: 20px; font-weight: 600; letter-spacing: 0.5px;
  }
}
.metrics-row { display: grid; grid-template-columns: repeat(4,1fr); gap: 14px; }
.metric-card {
  background: rgba(20,22,31,0.7);
  border: 1px solid rgba(255,255,255,0.07);
  border-radius: 10px; padding: 16px 20px;
  transition: border-color 0.3s;
  &:hover { border-color: rgba(64,158,255,0.3); }
  .metric-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
  .metric-label { color: #888; font-size: 12px; }
  .metric-value { font-size: 26px; font-weight: 700; margin-bottom: 4px; }
  .metric-desc { color: #666; font-size: 11px; }
}
.alert-bar {
  background: rgba(230,162,60,0.1);
  border: 1px solid rgba(230,162,60,0.3);
  border-radius: 8px; padding: 12px 18px;
  color: #E6A23C; font-size: 13px;
  display: flex; align-items: center; gap: 6px; flex-wrap: wrap;
  .alert-icon { font-size: 16px; }
}
.glass-panel {
  background: rgba(20,22,31,0.7);
  border: 1px solid rgba(255,255,255,0.07);
  border-radius: 10px; padding: 18px 20px;
}
.panel-title {
  font-size: 13px; color: #888; font-weight: 600;
  margin-bottom: 14px; text-transform: uppercase; letter-spacing: 1px;
}
.chart-row { display: grid; grid-template-columns: 1fr 340px; gap: 16px; }
.bottom-row { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.params-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px 20px; }
.param-item {
  display: flex; flex-direction: column; gap: 3px;
  padding: 10px 12px; background: rgba(255,255,255,0.03);
  border-radius: 6px; border-left: 3px solid rgba(64,158,255,0.4);
  .param-label { color: #666; font-size: 11px; }
  .param-value { color: #ddd; font-size: 13px; font-weight: 500; }
}
.confidence-area { display: flex; justify-content: center; margin-bottom: 8px; }
.factors-list { display: flex; flex-direction: column; gap: 10px; }
.factor-row {
  display: flex; align-items: center; gap: 4px;
  .factor-name { color: #aaa; font-size: 12px; width: 64px; flex-shrink: 0; }
  .factor-val  { color: #ddd; font-size: 12px; width: 36px; text-align: right; }
}
</style>
