<template>
  <div class="login-container">
    <div class="bg-slideshow">
      <div class="bg-layer">
        <span v-for="i in sliceCount" :key="`a-${i}`" class="bg-slice" :style="getSliceStyle(i - 1, currentImg)"></span>
      </div>
      <div class="bg-layer top">
        <span v-for="i in sliceCount" :key="`b-${i}`" class="bg-slice" :style="getSliceStyle(i - 1, nextImg)"></span>
      </div>
      <div class="bg-mask"></div>
    </div>

    <!-- 粒子背景 -->
    <div class="particles-bg">
      <div v-for="i in 50" :key="i" class="particle" :style="getParticleStyle(i)"></div>
    </div>
    <div class="aurora a1"></div>
    <div class="aurora a2"></div>
    
    <div class="auth-layout">
      <div class="hero-panel">
        <div class="hero-badge">SILK ROUTE · AGRI INTELLIGENCE</div>
        <h2 class="hero-title">一条会“呼吸”的
          <span>农产品数字丝路</span>
        </h2>
        <p class="hero-desc">从合作社到采购商，把价格预测、订单撮合、物流追踪串成一条可视化链路</p>

        <div
          ref="boardRef"
          class="signal-board"
          :style="boardStyle"
          @mousemove="handleBoardMove"
          @mouseleave="handleBoardLeave"
        >
          <div class="board-glare"></div>
          <div class="board-floor"></div>
          <div class="pulse-ring r1"></div>
          <div class="pulse-ring r2"></div>
          <div class="pulse-core"></div>
          <div class="data-node n1"></div>
          <div class="data-node n2"></div>
          <div class="data-node n3"></div>
          <div class="floating-tag t1">阿克苏苹果 ¥7.0</div>
          <div class="floating-tag t2">喀什红枣 ↑ 3.2%</div>
          <div class="floating-tag t3">冷链在途 18 单</div>
        </div>
      </div>

      <div class="login-box">
      <el-tabs v-model="activeTab" class="login-tabs">
        <el-tab-pane label="登录" name="login">
          <el-form :model="loginForm" :rules="loginRules" ref="loginFormRef" class="login-form">
            <el-form-item prop="username">
              <el-input 
                v-model="loginForm.username" 
                placeholder="请输入用户名"
                prefix-icon="User"
                size="large"
              />
            </el-form-item>
            <el-form-item prop="password">
              <el-input 
                v-model="loginForm.password" 
                type="password"
                placeholder="请输入密码"
                prefix-icon="Lock"
                size="large"
                show-password
                @keyup.enter="handleLogin"
              />
            </el-form-item>
            <el-form-item>
              <el-button 
                type="primary" 
                size="large" 
                class="login-btn"
                :loading="loading"
                @click="handleLogin"
              >
                登录
              </el-button>
            </el-form-item>
          </el-form>

          <div class="hint-panel">
            <div class="hint-title">快速体验</div>
            <div class="hint-line">管理员账号：<b>admin</b> / <b>admin123456</b></div>
            <div class="hint-line">普通用户请先在右侧“注册”中创建账号</div>
          </div>
        </el-tab-pane>
        
        <el-tab-pane label="注册" name="register">
          <el-form :model="registerForm" :rules="registerRules" ref="registerFormRef" class="login-form">
            <el-form-item prop="username">
              <el-input 
                v-model="registerForm.username" 
                placeholder="请输入用户名"
                prefix-icon="User"
                size="large"
              />
            </el-form-item>
            <el-form-item prop="password">
              <el-input 
                v-model="registerForm.password" 
                type="password"
                placeholder="请输入密码"
                prefix-icon="Lock"
                size="large"
                show-password
              />
            </el-form-item>
            <el-form-item prop="confirmPassword">
              <el-input 
                v-model="registerForm.confirmPassword" 
                type="password"
                placeholder="确认密码"
                prefix-icon="Lock"
                size="large"
                show-password
              />
            </el-form-item>
            <el-form-item prop="role">
              <el-select 
                v-model="registerForm.role" 
                placeholder="选择角色"
                size="large"
                style="width: 100%"
              >
                <el-option label="合作社" value="cooperative" />
                <el-option label="采购商" value="buyer" />
              </el-select>
            </el-form-item>
            <el-form-item>
              <el-button 
                type="primary" 
                size="large" 
                class="login-btn"
                :loading="loading"
                @click="handleRegister"
              >
                注册
              </el-button>
            </el-form-item>
          </el-form>

          <div class="role-guide">
            <div class="guide-item cooperative">
              <div class="guide-title">合作社</div>
              <div class="guide-text">发布产品、管理库存、处理销售订单</div>
            </div>
            <div class="guide-item buyer">
              <div class="guide-title">采购商</div>
              <div class="guide-text">浏览货源、下采购单、跟踪物流状态</div>
            </div>
          </div>
        </el-tab-pane>
      </el-tabs>
    </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'
import { login, register } from '@/api/auth'

const router = useRouter()
const userStore = useUserStore()

const activeTab = ref('login')
const loading = ref(false)
const loginFormRef = ref(null)
const registerFormRef = ref(null)
const boardRef = ref(null)
const tiltX = ref(-8)
const tiltY = ref(10)
const glowX = ref(58)
const glowY = ref(42)

const boardStyle = computed(() => ({
  '--rx': `${tiltX.value}deg`,
  '--ry': `${tiltY.value}deg`,
  '--gx': `${glowX.value}%`,
  '--gy': `${glowY.value}%`
}))

const backgroundImages = [
  // 稻田俯拍
  'https://images.unsplash.com/photo-1500382017468-9049fed747ef?w=1920&q=80&fit=crop',
  // 农田麦穗
  'https://images.unsplash.com/photo-1464226184884-fa280b87c399?w=1920&q=80&fit=crop',
  // 水稻插秧
  'https://images.unsplash.com/photo-1586771107445-d3ca888129ff?w=1920&q=80&fit=crop',
  // 农民田间劳作
  'https://images.unsplash.com/photo-1592982537447-7440770cbfc9?w=1920&q=80&fit=crop',
  // 金色麦田
  'https://images.unsplash.com/photo-1574323347407-f5e1ad6d020b?w=1920&q=80&fit=crop',
  // 绿色农业梯田
  'https://images.unsplash.com/photo-1510172951991-856a654063f9?w=1920&q=80&fit=crop',
]

const sliceCount = 8
const currentBgIndex = ref(0)
let slideshowTimer = null

const currentImg = computed(() => backgroundImages[currentBgIndex.value % backgroundImages.length] || backgroundImages[0])
const nextImg = computed(() => backgroundImages[(currentBgIndex.value + 1) % backgroundImages.length] || backgroundImages[0])

const layerAStyle = computed(() => ({
  '--bg-url': `url("${currentImg.value}")`
}))

const layerBStyle = computed(() => ({
  '--bg-url': `url("${nextImg.value}")`
}))

const getSliceStyle = (idx, imgUrl) => ({
  left: `${(idx / sliceCount) * 100}%`,
  width: `${100 / sliceCount}%`,
  '--slice-i': idx,
  backgroundImage: `url("${imgUrl}")`,
  backgroundSize: `${sliceCount * 100}% 100%`,
  backgroundPosition: `${(idx / (sliceCount - 1)) * 100}% 50%`
})

const loginForm = reactive({
  username: '',
  password: ''
})

const registerForm = reactive({
  username: '',
  password: '',
  confirmPassword: '',
  role: 'cooperative'
})

const loginRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

const registerRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度在 3 到 20 个字符', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于 6 个字符', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value !== registerForm.password) {
          callback(new Error('两次输入密码不一致'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ],
  role: [{ required: true, message: '请选择角色', trigger: 'change' }]
}

const handleLogin = async () => {
  await loginFormRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        const res = await login(loginForm)
        userStore.setToken(res.access)
        userStore.setRefreshToken(res.refresh)
        // 后端返回 user 信息直接保存
        if (res.user) {
          userStore.setUser(res.user)
        } else {
          // 否则请求 profile
          try {
            const { getUserProfile } = await import('@/api/auth')
            const profile = await getUserProfile()
            userStore.setUser(profile)
          } catch (e) {
            userStore.setUser({ username: loginForm.username, role: 'user', is_staff: false, is_superuser: false })
          }
        }
        ElMessage.success('登录成功')
        router.push('/')
      } catch (error) {
        ElMessage.error(error.response?.data?.detail || error.message || '登录失败，请检查用户名和密码')
      } finally {
        loading.value = false
      }
    }
  })
}

const handleRegister = async () => {
  await registerFormRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        await register({
          username: registerForm.username,
          password: registerForm.password,
          password_confirm: registerForm.confirmPassword,
          role: registerForm.role
        })
        ElMessage.success('注册成功，请登录')
        activeTab.value = 'login'
        loginForm.username = registerForm.username
        loginForm.password = ''
      } catch (error) {
        const data = error.response?.data
        const firstError = typeof data === 'object' && data
          ? Object.values(data).flat().join('；')
          : null
        ElMessage.error(firstError || error.message || '注册失败')
      } finally {
        loading.value = false
      }
    }
  })
}

const getParticleStyle = (i) => {
  const size = Math.random() * 4 + 2
  return {
    width: `${size}px`,
    height: `${size}px`,
    left: `${Math.random() * 100}%`,
    top: `${Math.random() * 100}%`,
    animationDelay: `${Math.random() * 3}s`,
    animationDuration: `${Math.random() * 10 + 10}s`
  }
}

const handleBoardMove = (event) => {
  if (!boardRef.value) return
  const rect = boardRef.value.getBoundingClientRect()
  const x = (event.clientX - rect.left) / rect.width
  const y = (event.clientY - rect.top) / rect.height

  tiltY.value = (x - 0.5) * 16
  tiltX.value = -(y - 0.5) * 16
  glowX.value = Math.round(x * 100)
  glowY.value = Math.round(y * 100)
}

const handleBoardLeave = () => {
  tiltX.value = -8
  tiltY.value = 10
  glowX.value = 58
  glowY.value = 42
}

onMounted(() => {
  slideshowTimer = window.setInterval(() => {
    currentBgIndex.value = (currentBgIndex.value + 1) % backgroundImages.length
  }, 3000)
})

onUnmounted(() => {
  if (slideshowTimer) {
    window.clearInterval(slideshowTimer)
    slideshowTimer = null
  }
})
</script>

<style scoped lang="scss">
.login-container {
  position: fixed;
  inset: 0;
  width: 100vw;
  height: 100vh;
  padding: 26px;
  background: linear-gradient(135deg, #080b1e 0%, #121938 45%, #0b1024 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

.bg-slideshow {
  position: absolute;
  inset: 0;
  overflow: hidden;
  z-index: 0;
}

.bg-layer {
  position: absolute;
  inset: 0;
  display: flex;
}

.bg-layer.top {
  animation: layerFade 1.2s ease-in-out infinite;
}

.bg-slice {
  position: absolute;
  top: 0;
  bottom: 0;
  background-size: cover !important;
  background-repeat: no-repeat !important;
  filter: grayscale(0.3) brightness(0.85) contrast(1.05);
  opacity: 0.92;
  animation: sliceFlip 3s ease-in-out infinite;
  animation-delay: calc(var(--slice-i) * 180ms);
}

.bg-mask {
  position: absolute;
  inset: 0;
  background:
    radial-gradient(circle at 25% 30%, rgba(255, 255, 255, 0.04), transparent 40%),
    radial-gradient(circle at 70% 65%, rgba(89, 196, 255, 0.07), transparent 38%),
    linear-gradient(115deg, rgba(5, 8, 21, 0.72), rgba(8, 14, 36, 0.76));
}

@keyframes sliceFlip {
  0%   { clip-path: inset(0 0 100% 0); opacity: 0; }
  30%  { clip-path: inset(0 0 0% 0);   opacity: 1; }
  100% { clip-path: inset(0 0 0% 0);   opacity: 1; }
}

@keyframes layerFade {
  0%, 30%  { opacity: 0; }
  55%, 100% { opacity: 1; }
}

.auth-layout {
  position: relative;
  z-index: 5;
  width: min(1280px, calc(100vw - 48px));
  min-height: min(760px, calc(100vh - 52px));
  display: grid;
  grid-template-columns: 1.15fr 0.85fr;
  gap: 18px;
  align-items: stretch;
  padding: 18px;
  border-radius: 24px;
  border: 1px solid rgba(123, 161, 255, 0.22);
  background: linear-gradient(145deg, rgba(10, 16, 40, 0.72), rgba(12, 19, 43, 0.54));
  box-shadow: 0 20px 56px rgba(3, 8, 26, 0.48);
}

.hero-panel {
  position: relative;
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 12px 28px 12px 16px;
}

.hero-panel::after {
  content: '';
  position: absolute;
  right: 0;
  top: 12%;
  height: 76%;
  width: 1px;
  background: linear-gradient(to bottom, transparent, rgba(129, 171, 255, 0.35), transparent);
}

.hero-badge {
  display: inline-block;
  padding: 6px 12px;
  border-radius: 999px;
  font-size: 11px;
  letter-spacing: 1.1px;
  color: #b7d4ff;
  border: 1px solid rgba(123, 174, 255, 0.34);
  background: rgba(48, 95, 220, 0.15);
}

.hero-title {
  margin-top: 16px;
  margin-bottom: 10px;
  font-size: 52px;
  line-height: 1.08;
  color: #ecf4ff;
  font-weight: 900;
  letter-spacing: 0.5px;

  span {
    display: block;
    background: linear-gradient(92deg, #8ab8ff 0%, #6ff7ff 48%, #f2f7ff 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }
}

.hero-desc {
  color: rgba(208, 225, 255, 0.75);
  max-width: 520px;
  line-height: 1.8;
  font-size: 15px;
}

.signal-board {
  --rx: -8deg;
  --ry: 10deg;
  --gx: 58%;
  --gy: 42%;
  margin-top: 26px;
  position: relative;
  width: 500px;
  max-width: 100%;
  aspect-ratio: 1.45 / 1;
  border-radius: 22px;
  border: 1px solid rgba(141, 174, 255, 0.28);
  background: linear-gradient(145deg, rgba(22, 35, 78, 0.82), rgba(11, 18, 40, 0.78));
  overflow: hidden;
  transform-style: preserve-3d;
  transform: perspective(860px) rotateX(var(--rx)) rotateY(var(--ry));
  transition: transform .18s ease-out;
  box-shadow:
    0 20px 40px rgba(0, 7, 28, 0.45),
    inset 0 1px 0 rgba(255, 255, 255, 0.08),
    inset 0 -22px 38px rgba(0, 0, 0, 0.3);
}

.signal-board::before {
  content: '';
  position: absolute;
  inset: 0;
  background:
    linear-gradient(rgba(141, 178, 255, 0.09) 1px, transparent 1px),
    linear-gradient(90deg, rgba(141, 178, 255, 0.09) 1px, transparent 1px);
  background-size: 28px 28px;
  opacity: .75;
  transform: translateZ(10px);
}

.board-floor {
  position: absolute;
  inset: auto 0 0 0;
  height: 45%;
  background: linear-gradient(to top, rgba(85, 131, 255, 0.16), transparent);
  transform: translateZ(14px);
}

.board-glare {
  position: absolute;
  inset: 0;
  background: radial-gradient(circle at var(--gx) var(--gy), rgba(170, 226, 255, 0.35), transparent 35%);
  mix-blend-mode: screen;
  opacity: 0.9;
  pointer-events: none;
  transform: translateZ(22px);
}

.pulse-ring {
  position: absolute;
  left: 50%;
  top: 50%;
  border: 1px solid rgba(109, 183, 255, 0.48);
  border-radius: 50%;
  transform: translate3d(-50%, -50%, 30px);
  animation: ping 4.5s ease-out infinite;
}

.r1 { width: 110px; height: 110px; }
.r2 { width: 190px; height: 190px; animation-delay: 1.2s; }

.pulse-core {
  position: absolute;
  left: 50%;
  top: 50%;
  width: 16px;
  height: 16px;
  transform: translate3d(-50%, -50%, 42px);
  border-radius: 50%;
  background: #5be4ff;
  box-shadow: 0 0 20px rgba(91, 228, 255, 0.8);
}

.data-node {
  position: absolute;
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: #9ad9ff;
  box-shadow: 0 0 12px rgba(154, 217, 255, 0.8);
  transform: translateZ(34px);
}

.n1 { left: 24%; top: 28%; }
.n2 { right: 20%; top: 34%; }
.n3 { left: 41%; bottom: 24%; }

.floating-tag {
  position: absolute;
  padding: 7px 11px;
  border-radius: 999px;
  font-size: 12px;
  color: #d8ecff;
  border: 1px solid rgba(128, 186, 255, 0.34);
  background: rgba(56, 96, 213, 0.27);
  backdrop-filter: blur(8px);
  animation: bob 5s ease-in-out infinite;
  transform: translateZ(38px);
}

.t1 { left: 8%; top: 22%; }
.t2 { right: 9%; top: 52%; animation-delay: .8s; }
.t3 { left: 28%; bottom: 12%; animation-delay: 1.4s; }

@keyframes ping {
  0% { opacity: .8; transform: translate(-50%, -50%) scale(0.78); }
  70% { opacity: 0; transform: translate(-50%, -50%) scale(1.15); }
  100% { opacity: 0; transform: translate(-50%, -50%) scale(1.22); }
}

@keyframes bob {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-7px); }
}

.aurora {
  position: absolute;
  border-radius: 999px;
  filter: blur(50px);
  opacity: 0.28;
  pointer-events: none;
  animation: drift 8s ease-in-out infinite;
}

.a1 {
  width: 280px;
  height: 280px;
  left: 18%;
  top: 18%;
  background: #4f7bff;
}

.a2 {
  width: 220px;
  height: 220px;
  right: 16%;
  bottom: 14%;
  background: #25d0ff;
  animation-delay: 1.6s;
}

@keyframes drift {
  0%, 100% { transform: translate(0, 0); }
  50% { transform: translate(12px, -14px); }
}

.particles-bg {
  position: absolute;
  width: 100%;
  height: 100%;
  overflow: hidden;
}

.particle {
  position: absolute;
  background: rgba(100, 200, 255, 0.6);
  border-radius: 50%;
  animation: float linear infinite;
}

@keyframes float {
  0% {
    transform: translateY(0) translateX(0);
    opacity: 0;
  }
  10% {
    opacity: 1;
  }
  90% {
    opacity: 1;
  }
  100% {
    transform: translateY(-100vh) translateX(50px);
    opacity: 0;
  }
}

.login-box {
  position: relative;
  z-index: 10;
  width: min(470px, 100%);
  justify-self: end;
  align-self: center;
  padding: 24px 24px 20px;
  background: rgba(15, 24, 54, 0.86);
  backdrop-filter: blur(16px);
  border-radius: 18px;
  border: 1px solid rgba(140, 173, 255, 0.2);
  box-shadow: 0 14px 34px rgba(3, 8, 28, 0.4);
}

.login-header {
  text-align: center;
  margin-bottom: 26px;
  
  .title {
    font-size: 48px;
    line-height: 1.05;
    font-weight: 900;
    letter-spacing: 1px;
    margin-bottom: 8px;
    background: linear-gradient(92deg, #8ea7ff 0%, #76f4ff 45%, #d6deff 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    text-shadow: 0 0 24px rgba(87, 136, 255, 0.4);
  }
  
  .subtitle {
    font-size: 13px;
    color: rgba(218, 230, 255, 0.72);
    letter-spacing: 3px;
    margin-bottom: 14px;
  }
}

.meta-strip {
  display: flex;
  gap: 8px;
  justify-content: center;
  flex-wrap: wrap;
}

.meta-pill {
  border: 1px solid rgba(143, 191, 255, 0.28);
  background: rgba(72, 118, 255, 0.1);
  color: #c7ddff;
  border-radius: 999px;
  padding: 4px 10px;
  font-size: 11px;
}

.login-tabs {
  :deep(.el-tabs__header) {
    margin-bottom: 22px;
  }
  
  :deep(.el-tabs__nav-wrap::after) {
    background-color: rgba(167, 189, 255, 0.18);
  }
  
  :deep(.el-tabs__item) {
    color: rgba(206, 221, 255, 0.64);
    font-size: 16px;
    letter-spacing: 1px;
    
    &.is-active {
      color: #8fb4ff;
      font-weight: 700;
    }
  }
  
  :deep(.el-tabs__active-bar) {
    height: 3px;
    border-radius: 3px;
    background: linear-gradient(90deg, #78a3ff 0%, #4dcdf8 100%);
  }
}

.login-form {
  :deep(.el-form-item) {
    margin-bottom: 16px;
  }

  :deep(.el-input__wrapper) {
    background-color: rgba(24, 31, 61, 0.86);
    border: 1px solid rgba(136, 165, 245, 0.2);
    border-radius: 12px;
    box-shadow: none;
    transition: border-color .25s ease, box-shadow .25s ease, transform .25s ease;
    
    &:hover {
      border-color: rgba(121, 165, 255, 0.58);
    }
    
    &.is-focus {
      border-color: #6ea6ff;
      box-shadow: 0 0 0 2px rgba(90, 148, 255, 0.22);
      transform: translateY(-1px);
    }
  }
  
  :deep(.el-input__inner) {
    color: #f2f7ff;
    letter-spacing: .2px;
    
    &::placeholder {
      color: rgba(188, 205, 246, 0.5);
    }
  }
  
  :deep(.el-input__prefix) {
    color: rgba(166, 195, 255, 0.72);
  }
  
  :deep(.el-select .el-input__wrapper) {
    background-color: rgba(24, 31, 61, 0.86);
  }
}

.login-btn {
  width: 100%;
  height: 50px;
  font-size: 16px;
  font-weight: 700;
  letter-spacing: 1px;
  background: linear-gradient(135deg, #5e8dff 0%, #4dd6ff 100%);
  border: none;
  border-radius: 12px;
  transition: all 0.28s;
  
  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 24px rgba(77, 160, 255, 0.38);
    filter: saturate(1.1);
  }
  
  &:active {
    transform: translateY(0);
  }
}

.hint-panel {
  margin-top: 10px;
  padding: 12px 14px;
  border-radius: 12px;
  background: linear-gradient(145deg, rgba(85, 98, 255, 0.16), rgba(52, 80, 206, 0.09));
  border: 1px solid rgba(137, 167, 255, 0.32);
  .hint-title { color: #d1deff; font-size: 12px; margin-bottom: 6px; letter-spacing: .8px; }
  .hint-line { color: rgba(227,235,255,0.8); font-size: 12px; line-height: 1.7; }
}

.role-guide {
  margin-top: 12px;
  display: grid;
  grid-template-columns: 1fr;
  gap: 8px;
  .guide-item {
    border-radius: 12px;
    padding: 11px 13px;
    border: 1px solid rgba(161, 184, 241, 0.2);
    .guide-title { color: #ecf2ff; font-size: 13px; font-weight: 700; margin-bottom: 4px; }
    .guide-text { color: rgba(209,223,255,0.72); font-size: 12px; }
    &.cooperative { background: linear-gradient(160deg, rgba(80, 172, 88, 0.14), rgba(34, 120, 58, 0.09)); border-color: rgba(124, 225, 141, 0.28); }
    &.buyer { background: linear-gradient(160deg, rgba(72, 136, 242, 0.14), rgba(40, 82, 194, 0.1)); border-color: rgba(122, 174, 255, 0.28); }
  }
}

@media (max-width: 1024px) {
  .login-container {
    padding: 14px;
  }

  .auth-layout {
    grid-template-columns: 1fr;
    width: min(840px, 100%);
    min-height: auto;
    gap: 10px;
    padding: 12px;
  }

  .hero-panel {
    padding: 8px;
  }

  .hero-panel::after {
    display: none;
  }

  .hero-title {
    font-size: 40px;
  }

  .signal-board {
    margin-top: 14px;
  }

  .login-box {
    width: 100%;
    justify-self: center;
  }
}

@media (max-width: 640px) {
  .login-container {
    padding: 10px;
  }

  .auth-layout {
    width: 100%;
    border-radius: 14px;
    padding: 8px;
  }

  .hero-panel {
    display: none;
  }

  .login-box {
    width: 100%;
    padding: 18px 14px 14px;
    border-radius: 12px;
  }
}
</style>
