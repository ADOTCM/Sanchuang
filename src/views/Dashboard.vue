<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { Money, Van, User, Timer } from '@element-plus/icons-vue'
import { getDashboardStats } from '@/api/dashboard'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'

delete L.Icon.Default.prototype._getIconUrl
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
  iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
})

const mapRef = ref(null)
let map = null
const loading = ref(true)
const selectedRegion = ref(null)
const showDetail = ref(false)
const $router = useRouter()

const stats = ref([
  { label: '全疆总交易额', value: '¥ 8,245,000', icon: Money, color: '#409EFF', sub: '+12.5%' },
  { label: '活跃订单数',   value: '342 单',      icon: Van,   color: '#E6A23C', sub: '实时更新' },
  { label: '活跃种植户',   value: '12,580 户',   icon: User,  color: '#67C23A', sub: '在线率 98%' },
  { label: '平均物流时效', value: '42 小时',     icon: Timer, color: '#F56C6C', sub: '提速 15%' },
])

const regions = [
  { name: '阿克苏', lat: 41.17, lng: 80.26, products: ['冰糖心苹果','核桃','棉花'], yield: '5000吨', storage: '充足', temp: 18, price: '¥8.5/kg', orders: 128, color: '#67C23A', desc: '阿克苏是新疆重要苹果产区，冰糖心苹果闻名全国' },
  { name: '库尔勒', lat: 41.72, lng: 86.15, products: ['香梨','棉花','番茄'],     yield: '4200吨', storage: '一般', temp: 20, price: '¥12/kg',  orders: 96,  color: '#E6A23C', desc: '库尔勒香梨是国家地理标志产品，皮薄汁多' },
  { name: '吐鲁番', lat: 42.95, lng: 89.19, products: ['葡萄','哈密瓜','长绒棉'], yield: '3100吨', storage: '紧张', temp: 28, price: '¥6.8/kg', orders: 74,  color: '#F56C6C', desc: '吐鲁番葡萄享誉海内外，无核白葡萄尤为突出' },
  { name: '哈密',   lat: 42.83, lng: 93.51, products: ['哈密瓜','大枣','葡萄干'], yield: '2800吨', storage: '充足', temp: 22, price: '¥4.5/kg', orders: 85,  color: '#67C23A', desc: '哈密瓜甜度高、口感好，是新疆最具代表性的特产' },
  { name: '喀什',   lat: 39.47, lng: 75.99, products: ['石榴','无花果','巴旦木'], yield: '6500吨', storage: '充足', temp: 19, price: '¥9/kg',   orders: 112, color: '#409EFF', desc: '喀什石榴和无花果产量居全疆首位' },
  { name: '和田',   lat: 37.11, lng: 79.92, products: ['核桃','红枣','桑葚'],     yield: '3200吨', storage: '一般', temp: 21, price: '¥28/kg',  orders: 67,  color: '#E6A23C', desc: '和田核桃个大皮薄，是新疆四大名果之一' },
  { name: '伊犁',   lat: 43.92, lng: 81.32, products: ['薰衣草蜂蜜','苹果','杏子'], yield: '4800吨', storage: '较少', temp: 15, price: '¥80/kg', orders: 45, color: '#909399', desc: '伊犁河谷气候宜人，薰衣草蜂蜜品质一流' },
  { name: '昌吉',   lat: 44.01, lng: 87.30, products: ['打瓜子','番茄','葵花籽'], yield: '3900吨', storage: '充足', temp: 16, price: '¥5.2/kg', orders: 58, color: '#67C23A', desc: '昌吉州是新疆重要粮食和特色农产品基地' },
]

const storageColor = (s) => ({ '充足': '#67C23A', '一般': '#E6A23C', '紧张': '#F56C6C', '较少': '#909399' }[s] || '#fff')

const productMap = {
  '阿克苏': 'apple', '库尔勒': 'pear', '吐鲁番': 'grape', '哈密': 'hami-melon',
  '喀什': 'pomegranate', '和田': 'walnut', '伊犁': 'honey', '昌吉': 'melon'
}

const goToAnalysis = () => {
  const productId = productMap[selectedRegion.value.name] || 'hami-melon'
  $router.push({ path: '/analysis', query: { product: productId } })
}

const initMap = () => {
  if (!mapRef.value) return
  map = L.map(mapRef.value, { center: [41.5, 85.0], zoom: 6, zoomControl: true, attributionControl: false })
  L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', { maxZoom: 18 }).addTo(map)

  regions.forEach(region => {
    const marker = L.circleMarker([region.lat, region.lng], {
      radius: 14, fillColor: region.color, color: '#fff', weight: 2, opacity: 1, fillOpacity: 0.85
    }).addTo(map)

    const labelIcon = L.divIcon({
      className: '',
      html: `<div style="color:#fff;font-size:12px;font-weight:bold;white-space:nowrap;text-shadow:0 0 4px #000;margin-left:20px;margin-top:-6px">${region.name}</div>`,
      iconAnchor: [0, 0],
    })
    L.marker([region.lat, region.lng], { icon: labelIcon, interactive: false }).addTo(map)

    marker.on('click', () => { selectedRegion.value = region; showDetail.value = true })
    marker.on('mouseover', () => marker.setStyle({ radius: 18, fillOpacity: 1 }))
    marker.on('mouseout',  () => marker.setStyle({ radius: 14, fillOpacity: 0.85 }))
  })
}

let refreshTimer = null
onMounted(async () => {
  try {
    const data = await getDashboardStats()
    stats.value[0].value = `¥ ${(data.total_amount || 0).toLocaleString()}`
    stats.value[1].value = `${data.total_orders || 0} 单`
    stats.value[2].value = `${data.total_products || 0} 个`
    stats.value[3].value = `${data.active_regions || 8} 个产区`
  } catch (e) { /* 静默 */ }
  initMap()
  refreshTimer = setInterval(async () => {
    try {
      const data = await getDashboardStats()
      stats.value[0].value = `¥ ${(data.total_amount || 0).toLocaleString()}`
    } catch (e) { /* 静默 */ }
  }, 30000)
})

onUnmounted(() => {
  clearInterval(refreshTimer)
  if (map) { map.remove(); map = null }
})
</script>

<template>
  <div class="dashboard-container">
    <div ref="mapRef" class="map-box"></div>
    <div class="map-title">
      <span class="title-text">新疆农产品产区实时监控</span>
      <span class="hint">点击标记查看详情</span>
    </div>
    <div class="cards-layout">
      <div v-for="(item, index) in stats" :key="index" class="data-card glass-panel">
        <div class="card-icon" :style="{ background: item.color }">
          <el-icon><component :is="item.icon" /></el-icon>
        </div>
        <div class="card-info">
          <div class="label">{{ item.label }}</div>
          <div class="value">{{ item.value }}</div>
          <div class="sub" :style="{ color: item.color }">{{ item.sub }}</div>
        </div>
      </div>
    </div>
    <transition name="slide">
      <div v-if="showDetail && selectedRegion" class="detail-panel glass-panel">
        <div class="detail-header">
          <span class="detail-title"><span :style="{color: selectedRegion.color}">●</span> {{ selectedRegion.name }}产区</span>
          <span class="close-btn" @click="showDetail=false">✕</span>
        </div>
        <p class="detail-desc">{{ selectedRegion.desc }}</p>
        <div class="detail-grid">
          <div class="detail-item">
            <span class="di-label">实时气温</span>
            <span class="di-value" style="color:#E6A23C">{{ selectedRegion.temp }}°C</span>
          </div>
          <div class="detail-item">
            <span class="di-label">预计产量</span>
            <span class="di-value">{{ selectedRegion.yield }}</span>
          </div>
          <div class="detail-item">
            <span class="di-label">仓储状态</span>
            <span class="di-value" :style="{color: storageColor(selectedRegion.storage)}">{{ selectedRegion.storage }}</span>
          </div>
          <div class="detail-item">
            <span class="di-label">参考价格</span>
            <span class="di-value" style="color:#67C23A">{{ selectedRegion.price }}</span>
          </div>
          <div class="detail-item">
            <span class="di-label">活跃订单</span>
            <span class="di-value" style="color:#409EFF">{{ selectedRegion.orders }} 单</span>
          </div>
        </div>
        <div class="detail-products">
          <span class="dp-label">主要产品：</span>
          <el-tag v-for="p in selectedRegion.products" :key="p" size="small" type="info" style="margin:2px">{{ p }}</el-tag>
        </div>
        <el-button type="primary" size="small" style="width:100%;margin-top:12px" @click="goToAnalysis">
          查看价格 AI 预测 →
        </el-button>
      </div>
    </transition>
  </div>
</template>

<style lang="scss" scoped>
.dashboard-container { position: relative; width: 100%; height: calc(100vh - 60px); overflow: hidden; }
.map-box { width: 100%; height: 100%; z-index: 0; }
.map-title {
  position: absolute; top: 16px; left: 50%; transform: translateX(-50%); z-index: 1000;
  background: rgba(10,12,22,0.8); backdrop-filter: blur(8px);
  border: 1px solid rgba(255,255,255,0.1); border-radius: 24px;
  padding: 8px 24px; display: flex; align-items: center; gap: 16px; pointer-events: none;
  .title-text { color: #fff; font-size: 15px; font-weight: 600; }
  .hint { color: #888; font-size: 12px; }
}
.cards-layout { position: absolute; top: 70px; left: 16px; width: 260px; display: flex; flex-direction: column; gap: 12px; z-index: 1000; }
.data-card { padding: 12px 16px; display: flex; align-items: center; gap: 12px; border-left: 3px solid var(--primary-color); transition: transform 0.2s; &:hover { transform: translateX(4px); } }
.glass-panel { background: rgba(10,12,22,0.82); backdrop-filter: blur(12px); border: 1px solid rgba(255,255,255,0.08); border-radius: 10px; box-shadow: 0 4px 16px rgba(0,0,0,0.4); }
.card-icon { width: 40px; height: 40px; border-radius: 10px; display: flex; align-items: center; justify-content: center; color: #fff; font-size: 20px; flex-shrink: 0; }
.card-info { flex: 1; .label { color: #888; font-size: 11px; margin-bottom: 2px; } .value { color: #fff; font-size: 17px; font-weight: bold; } .sub { font-size: 11px; font-weight: 500; margin-top: 1px; } }
.detail-panel { position: absolute; bottom: 20px; right: 16px; width: 300px; z-index: 1000; padding: 16px; }
.detail-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; .detail-title { color: #fff; font-size: 15px; font-weight: 700; } .close-btn { color: #888; cursor: pointer; font-size: 14px; &:hover { color: #fff; } } }
.detail-desc { color: #aaa; font-size: 12px; line-height: 1.6; margin-bottom: 12px; border-bottom: 1px solid rgba(255,255,255,0.06); padding-bottom: 10px; }
.detail-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-bottom: 12px; }
.detail-item { background: rgba(255,255,255,0.04); border-radius: 6px; padding: 8px 10px; display: flex; flex-direction: column; gap: 3px; .di-label { color: #666; font-size: 11px; } .di-value { color: #ddd; font-size: 14px; font-weight: 600; } }
.detail-products { .dp-label { color: #888; font-size: 12px; margin-right: 4px; } }
.slide-enter-active, .slide-leave-active { transition: all 0.3s ease; }
.slide-enter-from { opacity: 0; transform: translateY(20px); }
.slide-leave-to { opacity: 0; transform: translateY(20px); }
</style>
