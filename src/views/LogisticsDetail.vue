<script setup>
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import { getLogisticsDetail } from '@/api/logistics'

delete L.Icon.Default.prototype._getIconUrl
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
  iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
})

const trackingNumber = ref('')
const logisticsData = ref(null)
const mapRef = ref(null)
let map = null

// 物流路线数据（新疆产区到各地）
const routeData = {
  'aksu-beijing': {
    origin: { name: '阿克苏', lat: 41.17, lng: 80.26 },
    destination: { name: '北京', lat: 39.90, lng: 116.41 },
    waypoints: [
      { name: '乌鲁木齐中转', lat: 43.80, lng: 87.60 },
      { name: '兰州分拨', lat: 36.06, lng: 103.73 },
      { name: '郑州中心', lat: 34.75, lng: 113.65 }
    ]
  },
  'kashgar-shanghai': {
    origin: { name: '喀什', lat: 39.47, lng: 75.99 },
    destination: { name: '上海', lat: 31.23, lng: 121.47 },
    waypoints: [
      { name: '乌鲁木齐中转', lat: 43.80, lng: 87.60 },
      { name: '西安分拨', lat: 34.34, lng: 108.95 },
      { name: '南京中心', lat: 32.06, lng: 118.80 }
    ]
  },
  'hami-guangzhou': {
    origin: { name: '哈密', lat: 42.83, lng: 93.51 },
    destination: { name: '广州', lat: 23.13, lng: 113.26 },
    waypoints: [
      { name: '乌鲁木齐中转', lat: 43.80, lng: 87.60 },
      { name: '成都分拨', lat: 30.57, lng: 104.07 },
      { name: '长沙中心', lat: 28.21, lng: 112.94 }
    ]
  }
}

const timelineData = ref([])

const getStatusType = (status) => {
  const typeMap = {
    'preparing': 'info',
    'picked_up': 'warning',
    'in_transit': 'primary',
    'arrived': 'success',
    'delivered': 'success'
  }
  return typeMap[status] || 'info'
}

const getStatusText = (status) => {
  const textMap = {
    'preparing': '备货中',
    'picked_up': '已揽收',
    'in_transit': '运输中',
    'arrived': '已到达',
    'delivered': '已签收'
  }
  return textMap[status] || status
}

const generateMockLogistics = (trackNum) => {
  const routes = Object.keys(routeData)
  const route = routes[Math.floor(Math.random() * routes.length)]
  const routeInfo = routeData[route]
  const statuses = ['preparing', 'picked_up', 'in_transit', 'arrived', 'delivered']
  const currentStatus = statuses[Math.floor(Math.random() * statuses.length)]
  
  return {
    tracking_number: trackNum,
    origin: routeInfo.origin.name,
    destination: routeInfo.destination.name,
    current_location: routeInfo.waypoints[Math.floor(Math.random() * routeInfo.waypoints.length)].name,
    status: currentStatus,
    estimated_arrival: '2024-03-12 18:00',
    route: route,
    routeInfo: routeInfo
  }
}

const generateTimeline = (status) => {
  const now = new Date()
  const timeline = []
  
  if (status === 'delivered' || status === 'arrived') {
    timeline.push({
      time: new Date(now.getTime() - 2 * 60 * 60 * 1000).toLocaleString('zh-CN'),
      status: '已签收',
      location: '收货地址',
      icon: 'success'
    })
  }
  
  if (status === 'arrived' || status === 'in_transit' || status === 'delivered') {
    timeline.push({
      time: new Date(now.getTime() - 4 * 60 * 60 * 1000).toLocaleString('zh-CN'),
      status: '已到达',
      location: '目的地分拨中心',
      icon: 'success'
    })
  }
  
  if (status === 'in_transit' || status === 'arrived' || status === 'delivered') {
    timeline.push({
      time: new Date(now.getTime() - 8 * 60 * 60 * 1000).toLocaleString('zh-CN'),
      status: '运输中',
      location: '中转站',
      icon: 'primary'
    })
  }
  
  if (status === 'picked_up' || status === 'in_transit' || status === 'arrived' || status === 'delivered') {
    timeline.push({
      time: new Date(now.getTime() - 12 * 60 * 60 * 1000).toLocaleString('zh-CN'),
      status: '已揽收',
      location: '产地仓库',
      icon: 'warning'
    })
  }
  
  timeline.push({
    time: new Date(now.getTime() - 24 * 60 * 60 * 1000).toLocaleString('zh-CN'),
    status: '待发货',
    location: '合作社仓库',
    icon: 'info'
  })
  
  return timeline
}

const searchLogistics = async () => {
  if (!trackingNumber.value) {
    ElMessage.warning('请输入订单ID或物流单号')
    return
  }
  
  try {
    // 模拟 API 调用
    logisticsData.value = generateMockLogistics(trackingNumber.value)
    timelineData.value = generateTimeline(logisticsData.value.status)
    await nextTick()
    initMap()
  } catch (error) {
    ElMessage.error('查询失败，请检查单号是否正确')
  }
}

const initMap = () => {
  if (!mapRef.value || !logisticsData.value) return
  
  if (map) map.remove()
  
  const routeInfo = logisticsData.value.routeInfo
  const centerLat = (routeInfo.origin.lat + routeInfo.destination.lat) / 2
  const centerLng = (routeInfo.origin.lng + routeInfo.destination.lng) / 2
  
  map = L.map(mapRef.value, {
    center: [centerLat, centerLng],
    zoom: 5,
    zoomControl: true,
    attributionControl: false
  })
  
  L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
    maxZoom: 18
  }).addTo(map)
  
  // 起点标记
  L.circleMarker([routeInfo.origin.lat, routeInfo.origin.lng], {
    radius: 12,
    fillColor: '#67C23A',
    color: '#fff',
    weight: 2,
    opacity: 1,
    fillOpacity: 0.85
  }).addTo(map).bindPopup(`<b>${routeInfo.origin.name}</b><br>起点`)
  
  // 终点标记
  L.circleMarker([routeInfo.destination.lat, routeInfo.destination.lng], {
    radius: 12,
    fillColor: '#409EFF',
    color: '#fff',
    weight: 2,
    opacity: 1,
    fillOpacity: 0.85
  }).addTo(map).bindPopup(`<b>${routeInfo.destination.name}</b><br>终点`)
  
  // 中转点标记
  routeInfo.waypoints.forEach((point, idx) => {
    L.circleMarker([point.lat, point.lng], {
      radius: 8,
      fillColor: '#E6A23C',
      color: '#fff',
      weight: 2,
      opacity: 1,
      fillOpacity: 0.85
    }).addTo(map).bindPopup(`<b>${point.name}</b><br>中转站 ${idx + 1}`)
  })
  
  // 绘制路线
  const allPoints = [
    [routeInfo.origin.lat, routeInfo.origin.lng],
    ...routeInfo.waypoints.map(p => [p.lat, p.lng]),
    [routeInfo.destination.lat, routeInfo.destination.lng]
  ]
  
  L.polyline(allPoints, {
    color: '#46bee9',
    weight: 3,
    opacity: 0.7,
    dashArray: '5, 5'
  }).addTo(map)
}

onMounted(() => {
  // 默认查询一个订单
  trackingNumber.value = 'LGS' + Math.random().toString(36).substr(2, 9).toUpperCase()
  searchLogistics()
})

onUnmounted(() => {
  if (map) map.remove()
})
</script>

<template>
  <div class="logistics-detail">
    <div class="page-header">
      <h2>物流追踪</h2>
      <el-input 
        v-model="trackingNumber" 
        placeholder="请输入订单ID或物流单号"
        style="width: 300px"
        @keyup.enter="searchLogistics"
      >
        <template #append>
          <el-button @click="searchLogistics">查询</el-button>
        </template>
      </el-input>
    </div>

    <div v-if="logisticsData" class="content-grid">
      <!-- 物流信息卡片 -->
      <div class="glass-panel info-card">
        <h3>物流信息</h3>
        <div class="info-item">
          <span class="label">物流单号：</span>
          <span class="value">{{ logisticsData.tracking_number }}</span>
        </div>
        <div class="info-item">
          <span class="label">起点：</span>
          <span class="value">{{ logisticsData.origin }}</span>
        </div>
        <div class="info-item">
          <span class="label">终点：</span>
          <span class="value">{{ logisticsData.destination }}</span>
        </div>
        <div class="info-item">
          <span class="label">当前位置：</span>
          <span class="value">{{ logisticsData.current_location }}</span>
        </div>
        <div class="info-item">
          <span class="label">状态：</span>
          <el-tag :type="getStatusType(logisticsData.status)">
            {{ getStatusText(logisticsData.status) }}
          </el-tag>
        </div>
        <div class="info-item">
          <span class="label">预计到达：</span>
          <span class="value">{{ logisticsData.estimated_arrival }}</span>
        </div>
      </div>

      <!-- 物流地图 -->
      <div class="glass-panel map-container">
        <h3>运输路线</h3>
        <div ref="mapRef" class="map-chart"></div>
      </div>

      <!-- 物流时间线 -->
      <div class="glass-panel timeline-container">
        <h3>物流动态</h3>
        <el-timeline>
          <el-timeline-item
            v-for="(item, index) in timelineData"
            :key="index"
            :timestamp="item.time"
            :type="item.icon"
            placement="top"
          >
            <div class="timeline-content">
              <div class="timeline-title">{{ item.status }}</div>
              <div class="timeline-desc">{{ item.location }}</div>
            </div>
          </el-timeline-item>
        </el-timeline>
      </div>
    </div>

    <div v-else class="empty-state">
      <el-empty description="请输入订单ID或物流单号查询物流信息" />
    </div>
  </div>
</template>

<style scoped lang="scss">
.logistics-detail {
  padding: 20px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  
  h2 {
    font-size: 24px;
    color: #fff;
    margin: 0;
  }
}

.content-grid {
  display: grid;
  grid-template-columns: 1fr 2fr;
  gap: 20px;
  
  .timeline-container {
    grid-column: 1 / -1;
  }
}

.glass-panel {
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(10px);
  border-radius: 12px;
  padding: 20px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  
  h3 {
    color: #fff;
    margin: 0 0 20px 0;
    font-size: 18px;
  }
}

.info-card {
  .info-item {
    display: flex;
    align-items: center;
    margin-bottom: 16px;
    
    .label {
      color: rgba(255, 255, 255, 0.6);
      min-width: 100px;
    }
    
    .value {
      color: #fff;
      font-weight: 500;
    }
  }
}

.map-container {
  .map-chart {
    width: 100%;
    height: 400px;
    border-radius: 8px;
    overflow: hidden;
  }
}

.timeline-container {
  :deep(.el-timeline) {
    padding-left: 0;
  }
  
  .timeline-content {
    .timeline-title {
      color: #fff;
      font-weight: 600;
      margin-bottom: 4px;
    }
    
    .timeline-desc {
      color: rgba(255, 255, 255, 0.6);
      font-size: 14px;
    }
  }
}

.empty-state {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 400px;
}
</style>
