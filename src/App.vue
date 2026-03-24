<script setup>
import { RouterView, useRoute, useRouter } from 'vue-router'
import { computed, ref, onMounted, onUnmounted } from 'vue'
import { DataLine, TrendCharts, Goods, Management, Location, Setting, UserFilled } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const activeIndex = computed(() => route.path)

// 实时时钟
const currentTime = ref('')
let timer = null
const updateTime = () => { currentTime.value = new Date().toLocaleString('zh-CN') }
onMounted(() => { updateTime(); timer = setInterval(updateTime, 1000) })
onUnmounted(() => clearInterval(timer))

const handleLogout = () => {
  userStore.logout()
  router.push('/login')
}
</script>

<template>
  <div class="common-layout">
    <!-- 登录页不显示侧边栏 -->
    <template v-if="route.path === '/login'">
      <RouterView />
    </template>
    <template v-else>
      <el-container class="h-screen app-container">
        <el-aside width="240px" class="glass-sidebar">
          <div class="logo-area">
            <h1 class="app-title">丝路农链 <span class="subtitle">DATA</span></h1>
            <p class="app-desc">Silk Road Agri-Chain</p>
          </div>
          
          <el-menu
            :default-active="activeIndex"
            class="el-menu-vertical-demo"
            router
            text-color="#a1a1aa"
            active-text-color="#409EFF"
          >
            <div class="menu-group-label">核心功能</div>
            <el-menu-item index="/">
              <el-icon><DataLine /></el-icon>
              <span>驾驶舱 | Dashboard</span>
            </el-menu-item>
            <el-menu-item index="/analysis">
              <el-icon><TrendCharts /></el-icon>
              <span>价格 AI | Analysis</span>
            </el-menu-item>
            <el-menu-item index="/trade">
              <el-icon><Goods /></el-icon>
              <span>撮合交易 | Trade</span>
            </el-menu-item>
            <el-menu-item index="/logistics-detail">
              <el-icon><Location /></el-icon>
              <span>物流追踪 | Logistics</span>
            </el-menu-item>
            <div class="menu-group-label">数据管理</div>
            <el-menu-item index="/data-management">
              <el-icon><Management /></el-icon>
              <span>数据管理 | Data</span>
            </el-menu-item>
            <div class="menu-group-label">系统</div>
            <el-menu-item index="/system-info">
              <el-icon><Setting /></el-icon>
              <span>系统信息 | System</span>
            </el-menu-item>
            <el-menu-item index="/competition">
              <el-icon><DataLine /></el-icon>
              <span>竞品分析 | Competition</span>
            </el-menu-item>
            <template v-if="userStore.isAdmin">
              <div class="menu-group-label" style="color:#F56C6C">管理员</div>
              <el-menu-item index="/admin">
                <el-icon><UserFilled /></el-icon>
                <span style="color:#F56C6C">管理后台 | Admin</span>
              </el-menu-item>
            </template>
          </el-menu>

          <div class="system-status">
            <p class="status-item"><span class="dot online"></span> 系统在线</p>
            <p class="status-item">Delay: 12ms</p>
            <p class="status-item logout-btn" v-if="userStore.isLoggedIn" @click="handleLogout">退出登录</p>
          </div>
        </el-aside>
        
        <el-container>
          <el-header class="glass-header">
            <div class="header-left">
              <span>当前区域: </span> <span class="hl-text">新疆维吾尔自治区 (全域)</span>
            </div>
            <div class="header-right">
               <el-tag type="success" effect="dark" round>Live Data</el-tag>
               <span class="time-display">{{ currentTime }}</span>
            </div>
          </el-header>
          
          <el-main class="main-content">
            <RouterView v-slot="{ Component }">
              <transition name="page" mode="out-in">
                <component :is="Component" />
              </transition>
            </RouterView>
          </el-main>
        </el-container>
      </el-container>
    </template>
  </div>
</template>

<style lang="scss">
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

:root {
  --bg-color: #0b0c15;
  --panel-bg: rgba(20, 22, 31, 0.8);
  --border-color: rgba(255, 255, 255, 0.1);
  --primary-color: #409EFF;
  --accent-color: #00ffc8;
}

html, body {
  background-color: var(--bg-color);
  font-family: 'Inter', 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', Arial, sans-serif;
  overflow: hidden;
  height: 100%;
}

.h-screen {
  height: 100vh;
}

.app-container {
  background: radial-gradient(circle at 50% 50%, #1a1d2d 0%, #0b0c15 100%);
  color: #fff;
}

.glass-sidebar {
  background: rgba(15, 17, 26, 0.95);
  border-right: 1px solid var(--border-color);
  display: flex;
  flex-direction: column;

  .logo-area {
    padding: 24px;
    border-bottom: 1px solid var(--border-color);
    
    .app-title {
      font-size: 20px;
      font-weight: 700;
      color: #fff;
      margin: 0;
      letter-spacing: 1px;
      
      .subtitle {
        color: var(--primary-color);
        font-size: 12px;
        vertical-align: super;
      }
    }
  }

  .el-menu {
    background: transparent;
    border: none;
  }

  .el-menu-item {
    margin: 4px 12px;
    border-radius: 8px;
    height: 50px;
    
    &:hover, &.is-active {
      background: rgba(64, 158, 255, 0.1) !important;
      color: #fff !important;
    }
    
    &.is-active::before {
      content: '';
      position: absolute;
      left: 0;
      top: 50%;
      transform: translateY(-50%);
      height: 20px;
      width: 4px;
      background: var(--primary-color);
      border-radius: 0 4px 4px 0;
    }
  }
  
  .system-status {
    margin-top: auto;
    padding: 24px;
    border-top: 1px solid var(--border-color);
    font-size: 12px;
    color: #666;
    
    .status-item {
      display: flex;
      align-items: center;
      margin-bottom: 4px;
    }
    
    .dot {
      width: 6px;
      height: 6px;
      border-radius: 50%;
      margin-right: 6px;
      &.online { background: #67c23a; box-shadow: 0 0 8px #67c23a; }
    }
  }
}

.glass-header {
  height: 60px;
  background: rgba(15, 17, 26, 0.6);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--border-color);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  
  .header-left {
    font-size: 14px;
    color: #888;
    .hl-text { color: #fff; font-weight: 500; margin-left: 8px; }
  }
  
  .header-right {
    display: flex;
    align-items: center;
    gap: 16px;
    
    .time-display {
      font-family: 'Courier New', monospace;
      font-size: 14px;
      color: var(--primary-color);
      text-shadow: 0 0 10px rgba(64, 158, 255, 0.4);
    }
  }
}

.main-content {
  padding: 0;
  overflow-y: auto;
  height: calc(100vh - 60px);
  background: transparent;
}

/* 页面切换过渡动画 */
.page-enter-active,
.page-leave-active {
  transition: all 0.25s ease;
}
.page-enter-from {
  opacity: 0;
  transform: translateY(12px);
}
.page-leave-to {
  opacity: 0;
  transform: translateY(-12px);
}

/* 菜单分组标签 */
.menu-group-label {
  padding: 16px 20px 6px;
  font-size: 11px;
  color: rgba(255,255,255,0.25);
  text-transform: uppercase;
  letter-spacing: 1.5px;
  font-weight: 600;
}

.app-desc {
  font-size: 11px;
  color: rgba(255,255,255,0.3);
  margin-top: 4px;
  letter-spacing: 1px;
}

.logout-btn {
  cursor: pointer;
  color: #F56C6C !important;
  margin-top: 8px;
  
  &:hover {
    color: #ff8f8f !important;
  }
}

::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}
::-webkit-scrollbar-track {
  background: transparent;
}
::-webkit-scrollbar-thumb {
  background: #333;
  border-radius: 3px;
}
</style>
