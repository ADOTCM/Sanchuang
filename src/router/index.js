import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
    history: createWebHistory(import.meta.env.BASE_URL),
    routes: [
        {
            path: '/login',
            name: 'login',
            component: () => import('../views/Login.vue'),
            meta: { requiresAuth: false }
        },
        {
            path: '/',
            name: 'dashboard',
            component: () => import('../views/Dashboard.vue'),
            meta: { requiresAuth: true }
        },
        {
            path: '/analysis',
            name: 'analysis',
            component: () => import('../views/Analysis.vue'),
            meta: { requiresAuth: true }
        },
        {
            path: '/trade',
            name: 'trade',
            component: () => import('../views/Trade.vue'),
            meta: { requiresAuth: true }
        },
        {
            path: '/data-management',
            name: 'data-management',
            component: () => import('../views/DataManagement.vue'),
            meta: { requiresAuth: true }
        },
        {
            path: '/logistics-detail',
            name: 'logistics-detail',
            component: () => import('../views/LogisticsDetail.vue'),
            meta: { requiresAuth: true }
        },
        {
            path: '/system-info',
            name: 'system-info',
            component: () => import('../views/SystemInfo.vue'),
            meta: { requiresAuth: true }
        },
        {
            path: '/admin',
            name: 'admin',
            component: () => import('../views/AdminPanel.vue'),
            meta: { requiresAuth: true, requiresAdmin: true }
        },
        {
            path: '/competition',
            name: 'competition',
            component: () => import('../views/CompetitionAnalysis.vue'),
            meta: { requiresAuth: true }
        }
    ]
})

// 路由守卫
router.beforeEach((to, from, next) => {
    const token = localStorage.getItem('token')
    const isStaff = localStorage.getItem('is_staff') === 'true'
    const isSuperuser = localStorage.getItem('is_superuser') === 'true'
    const isAdmin = isStaff || isSuperuser

    // 已登录且访问登录页，重定向到首页
    if (to.path === '/login' && token) {
        next('/')
        return
    }
    
    // 需要认证但未登录，重定向到登录页
    if (to.meta.requiresAuth && !token) {
        next('/login')
        return
    }
    
    // 需要管理员权限但不是管理员，重定向到首页
    if (to.meta.requiresAdmin && !isAdmin) {
        next('/')
        return
    }
    
    // 其他情况正常通过
    next()
})

export default router
