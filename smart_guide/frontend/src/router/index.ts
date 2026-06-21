import { createRouter, createWebHashHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    redirect: '/tourist'
  },
  {
    path: '/tourist',
    name: 'Tourist',
    component: () => import('@/views/tourist/TouristView.vue'),
    meta: { title: '智能导览' }
  },
  {
    path: '/admin',
    name: 'AdminLogin',
    component: () => import('@/views/admin/AdminLogin.vue'),
    meta: { title: '管理后台登录' }
  },
  {
    path: '/admin/dashboard',
    name: 'AdminDashboard',
    component: () => import('@/views/admin/AdminDashboard.vue'),
    meta: { title: '数据大屏', requiresAuth: true }
  },
  {
    path: '/admin/knowledge',
    name: 'KnowledgeBase',
    component: () => import('@/views/admin/KnowledgeBase.vue'),
    meta: { title: '知识库管理', requiresAuth: true }
  },
  {
    path: '/admin/digital-human',
    name: 'DigitalHumanConfig',
    component: () => import('@/views/admin/DigitalHumanConfig.vue'),
    meta: { title: '数字人管理', requiresAuth: true }
  },
  {
    path: '/admin/insights',
    name: 'TouristInsights',
    component: () => import('@/views/admin/TouristInsights.vue'),
    meta: { title: '游客洞察', requiresAuth: true }
  }
]

const router = createRouter({
  history: createWebHashHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  document.title = `${to.meta.title} - 灵境智游`
  
  if (to.meta.requiresAuth) {
    const token = localStorage.getItem('admin_token')
    if (!token) {
      next('/admin')
      return
    }
  }
  
  next()
})

export default router
