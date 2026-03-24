<script setup>
import { ref, onMounted } from 'vue'
import * as echarts from 'echarts'

const chartRef = ref(null)
let chart = null

// 竞品数据
const competitors = [
  { name: '丝路农链', x: 85, y: 90, size: 100, color: '#409EFF', type: '我们' },
  { name: '阿里农业', x: 70, y: 75, size: 80, color: '#E6A23C' },
  { name: '京东农场', x: 65, y: 70, size: 75, color: '#F56C6C' },
  { name: '拼多多农产', x: 60, y: 65, size: 70, color: '#67C23A' },
  { name: '传统电商', x: 40, y: 50, size: 60, color: '#909399' },
]

// 对比表格数据
const comparisonData = [
  { feature: '平台定位', ours: '新疆农产品专业交易平台', competitors: '综合电商平台' },
  { feature: '产品覆盖', ours: '新疆特色农产品（20+品类）', competitors: '全品类商品' },
  { feature: '价格预测', ours: 'LSTM AI 模型实时预测', competitors: '无或基础统计' },
  { feature: '物流追踪', ours: '全程可视化追踪 + 实时地图', competitors: '基础物流信息' },
  { feature: '用户角色', ours: '合作社/采购商/管理员三层', competitors: '买家/卖家二层' },
  { feature: '数据管理', ours: '超级管理员后台完整管理', competitors: '有限的商家后台' },
  { feature: '技术栈', ours: 'Vue3 + Django + LSTM', competitors: '传统技术栈' },
  { feature: '地域特色', ours: '深度聚焦新疆产区', competitors: '全国通用' },
]

const initChart = () => {
  if (!chartRef.value) return
  chart = echarts.init(chartRef.value, 'dark')
  
  const option = {
    backgroundColor: 'transparent',
    title: {
      text: '竞品分析：技术深度 vs 目标群体',
      left: 'center',
      top: 20,
      textStyle: { color: '#fff', fontSize: 18, fontWeight: 'bold' }
    },
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(0,0,0,0.8)',
      borderColor: '#00ffc8',
      textStyle: { color: '#fff' },
      formatter: (params) => {
        if (params.componentSubType === 'scatter') {
          const data = params.data
          return `<b>${data[3]}</b><br/>技术深度: ${data[0]}<br/>目标群体: ${data[1]}`
        }
        return params.name
      }
    },
    grid: { left: '15%', right: '10%', bottom: '15%', top: '15%' },
    xAxis: {
      type: 'value',
      name: '技术深度（传统撮合 vs 算法决策）',
      nameTextStyle: { color: '#888', fontSize: 12 },
      min: 0,
      max: 100,
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } },
      axisLabel: { color: '#888' }
    },
    yAxis: {
      type: 'value',
      name: '目标群体（C端零售 vs B端大宗）',
      nameTextStyle: { color: '#888', fontSize: 12 },
      min: 0,
      max: 100,
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } },
      axisLabel: { color: '#888' }
    },
    series: [
      {
        type: 'scatter',
        symbolSize: (data) => data[2] / 3,
        data: competitors.map(c => [c.x, c.y, c.size, c.name]),
        itemStyle: {
          color: (params) => competitors[params.dataIndex].color,
          opacity: 0.8,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: {
          show: true,
          formatter: (params) => params.data[3],
          color: '#fff',
          fontSize: 12,
          fontWeight: 'bold'
        }
      }
    ]
  }
  
  chart.setOption(option)
}

const handleResize = () => {
  chart?.resize()
}

onMounted(() => {
  initChart()
  window.addEventListener('resize', handleResize)
})
</script>

<template>
  <div class="competition-analysis">
    <div class="page-header">
      <h2>竞品分析与壁垒</h2>
      <p class="subtitle">Competitive Analysis & Barriers to Entry</p>
    </div>

    <!-- 四象限图 -->
    <div class="glass-panel chart-container">
      <div ref="chartRef" class="chart"></div>
    </div>

    <!-- 对比表格 -->
    <div class="glass-panel table-container">
      <h3>功能对比分析</h3>
      <el-table :data="comparisonData" style="width: 100%">
        <el-table-column prop="feature" label="功能特性" width="150" />
        <el-table-column label="丝路农链（我们）" width="300">
          <template #default="{ row }">
            <span class="our-feature">✓ {{ row.ours }}</span>
          </template>
        </el-table-column>
        <el-table-column label="竞争对手" width="300">
          <template #default="{ row }">
            <span class="competitor-feature">{{ row.competitors }}</span>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 核心壁垒 -->
    <div class="barriers-grid">
      <div class="barrier-card glass-panel">
        <div class="barrier-icon">🎯</div>
        <h4>地域专业化</h4>
        <p>深度聚焦新疆农产品，建立产区数据库和供应链网络，竞争对手难以复制</p>
      </div>
      <div class="barrier-card glass-panel">
        <div class="barrier-icon">🤖</div>
        <h4>AI 价格预测</h4>
        <p>自研 LSTM 模型，基于历史数据和市场因素预测价格，帮助用户决策</p>
      </div>
      <div class="barrier-card glass-panel">
        <div class="barrier-icon">📊</div>
        <h4>数据积累</h4>
        <p>交易数据、价格历史、物流信息等多维数据，形成竞争壁垒</p>
      </div>
      <div class="barrier-card glass-panel">
        <div class="barrier-icon">🔗</div>
        <h4>供应链整合</h4>
        <p>连接合作社、采购商、物流方，形成完整生态，切换成本高</p>
      </div>
    </div>

    <!-- 市场机会 -->
    <div class="glass-panel opportunities">
      <h3>市场机会</h3>
      <div class="opportunity-list">
        <div class="opportunity-item">
          <span class="number">1</span>
          <div>
            <h5>新疆农产品电商渗透率低</h5>
            <p>传统农产品销售渠道单一，线上化程度不足，市场空间大</p>
          </div>
        </div>
        <div class="opportunity-item">
          <span class="number">2</span>
          <div>
            <h5>B2B 农产品交易需求旺盛</h5>
            <p>采购商、经销商需要稳定的供应链和价格信息，我们提供专业解决方案</p>
          </div>
        </div>
        <div class="opportunity-item">
          <span class="number">3</span>
          <div>
            <h5>政策支持农业数字化</h5>
            <p>国家鼓励农业现代化和数字化转型，政策红利期</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style lang="scss" scoped>
.competition-analysis {
  padding: 20px;
}

.page-header {
  margin-bottom: 30px;
  h2 {
    font-size: 28px;
    color: #fff;
    margin: 0 0 8px 0;
    font-weight: 700;
  }
  .subtitle {
    color: #888;
    font-size: 13px;
    letter-spacing: 1px;
  }
}

.glass-panel {
  background: rgba(20, 22, 31, 0.8);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 12px;
  padding: 24px;
  margin-bottom: 20px;
  h3 {
    color: #fff;
    font-size: 16px;
    margin: 0 0 16px 0;
    font-weight: 600;
  }
}

.chart-container {
  .chart {
    width: 100%;
    height: 500px;
  }
}

.table-container {
  :deep(.el-table) {
    background: transparent;
    color: #ccc;
    th, td {
      background: transparent;
      border-color: rgba(255, 255, 255, 0.07);
    }
    th {
      color: #888;
      font-weight: 600;
    }
    tr:hover > td {
      background: rgba(255, 255, 255, 0.04);
    }
  }
  .our-feature {
    color: #67C23A;
    font-weight: 500;
  }
  .competitor-feature {
    color: #aaa;
  }
}

.barriers-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 20px;
}

.barrier-card {
  text-align: center;
  padding: 20px;
  transition: transform 0.3s;
  &:hover {
    transform: translateY(-4px);
  }
  .barrier-icon {
    font-size: 32px;
    margin-bottom: 12px;
  }
  h4 {
    color: #fff;
    font-size: 14px;
    margin: 0 0 8px 0;
    font-weight: 600;
  }
  p {
    color: #aaa;
    font-size: 12px;
    line-height: 1.6;
    margin: 0;
  }
}

.opportunities {
  .opportunity-list {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }
  .opportunity-item {
    display: flex;
    gap: 16px;
    .number {
      display: flex;
      align-items: center;
      justify-content: center;
      width: 40px;
      height: 40px;
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      border-radius: 50%;
      color: #fff;
      font-weight: 700;
      flex-shrink: 0;
    }
    h5 {
      color: #fff;
      font-size: 14px;
      margin: 0 0 4px 0;
      font-weight: 600;
    }
    p {
      color: #aaa;
      font-size: 13px;
      margin: 0;
      line-height: 1.6;
    }
  }
}

@media (max-width: 1200px) {
  .barriers-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
