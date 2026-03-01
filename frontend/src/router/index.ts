import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import { useUserStore } from '@/stores/user'

const routes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/login/index.vue'),
    meta: { title: '登录', requiresAuth: false },
  },
  {
    path: '/',
    component: () => import('@/views/layout/index.vue'),
    redirect: '/dashboard',
    meta: { requiresAuth: true },
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/dashboard/index.vue'),
        meta: { title: '仪表盘', icon: 'Odometer' },
      },
      {
        path: 'monitor',
        name: 'Monitor',
        meta: { title: '环境监测', icon: 'Monitor' },
        children: [
          {
            path: 'realtime',
            name: 'RealtimeMonitor',
            component: () => import('@/views/monitor/realtime.vue'),
            meta: { title: '实时监测' },
          },
          {
            path: 'history',
            name: 'HistoryData',
            component: () => import('@/views/monitor/history.vue'),
            meta: { title: '历史数据' },
          },
        ],
      },
      {
        path: 'device',
        name: 'Device',
        meta: { title: '设备管理', icon: 'Cpu' },
        children: [
          {
            path: 'list',
            name: 'DeviceList',
            component: () => import('@/views/device/index.vue'),
            meta: { title: '设备列表' },
          },
          {
            path: 'control',
            name: 'DeviceControl',
            component: () => import('@/views/device/control.vue'),
            meta: { title: '设备控制' },
          },
        ],
      },
      {
        path: 'farm',
        name: 'Farm',
        component: () => import('@/views/farm/index.vue'),
        meta: { title: '农场管理', icon: 'OfficeBuilding' },
      },
      {
        path: 'crop',
        name: 'Crop',
        component: () => import('@/views/crop/index.vue'),
        meta: { title: '作物管理', icon: 'Grape' },
      },
      {
        path: 'alert',
        name: 'Alert',
        meta: { title: '预警管理', icon: 'Bell' },
        children: [
          {
            path: 'list',
            name: 'AlertList',
            component: () => import('@/views/alert/index.vue'),
            meta: { title: '预警列表' },
          },
          {
            path: 'threshold',
            name: 'AlertThreshold',
            component: () => import('@/views/alert/threshold.vue'),
            meta: { title: '预警阈值' },
          },
        ],
      },
      {
        path: 'ai-decision',
        name: 'AIDecision',
        component: () => import('@/views/ai-decision/index.vue'),
        meta: { title: 'AI决策', icon: 'MagicStick' },
      },
      {
        path: 'admin',
        name: 'Admin',
        meta: { title: '系统管理', icon: 'Setting', requiresSuperadmin: true },
        children: [
          {
            path: 'dashboard',
            name: 'AdminDashboard',
            component: () => import('@/views/admin/dashboard.vue'),
            meta: { title: '管理仪表盘', requiresSuperadmin: true },
          },
          {
            path: 'users',
            name: 'AdminUsers',
            component: () => import('@/views/admin/users.vue'),
            meta: { title: '用户管理', requiresSuperadmin: true },
          },
        ],
      },
      {
        path: 'user',
        name: 'User',
        component: () => import('@/views/user/index.vue'),
        meta: { title: '个人中心', icon: 'User' },
      },
    ],
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/error/404.vue'),
    meta: { title: '404' },
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// Navigation guard
router.beforeEach((to, from, next) => {
  // Set page title
  document.title = `${to.meta.title || '智慧农业'} - 智慧农业管理系统`

  const userStore = useUserStore()
  const requiresAuth = to.meta.requiresAuth !== false
  const requiresSuperadmin = to.meta.requiresSuperadmin === true

  if (requiresAuth && !userStore.isLoggedIn) {
    next({ name: 'Login', query: { redirect: to.fullPath } })
  } else if (to.name === 'Login' && userStore.isLoggedIn) {
    next({ name: 'Dashboard' })
  } else if (requiresSuperadmin && userStore.userRole !== 'superadmin') {
    // Redirect to dashboard if not superadmin
    next({ name: 'Dashboard' })
  } else {
    next()
  }
})

export default router
