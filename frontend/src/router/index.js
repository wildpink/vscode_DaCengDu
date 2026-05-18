import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'
import { logPageView, createModuleLogger } from '@/utils/logger'

const routerLogger = createModuleLogger('Router')

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { title: '登录', requiresAuth: false }
  },
  {
    path: '/',
    component: () => import('@/layouts/MainLayout.vue'),
    redirect: '/dashboard',
    meta: { requiresAuth: true },
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard.vue'),
        meta: { title: '首页', requiresAuth: true }
      },
      {
        path: 'courses',
        name: 'Courses',
        component: () => import('@/views/courses/CourseList.vue'),
        meta: { title: '课程管理', requiresAuth: true }
      },
      {
        path: 'courses/:id',
        name: 'CourseDetail',
        component: () => import('@/views/courses/CourseDetail.vue'),
        meta: { title: '课程详情', requiresAuth: true }
      },
      {
        path: 'classes/:id',
        name: 'ClassDetail',
        component: () => import('@/views/courses/ClassDetail.vue'),
        meta: { title: '班级详情', requiresAuth: true }
      },
      {
        path: 'score-upload',
        name: 'ScoreUpload',
        component: () => import('@/views/scores/ScoreUpload.vue'),
        meta: { title: '成绩导入', requiresAuth: true }
      },
      {
        path: 'achievement',
        name: 'Achievement',
        component: () => import('@/views/scores/Achievement.vue'),
        meta: { title: '达成度分析', requiresAuth: true }
      },
      {
        path: 'reports',
        name: 'Reports',
        component: () => import('@/views/reports/ReportList.vue'),
        meta: { title: '报表中心', requiresAuth: true }
      },
      {
        path: 'sharing',
        name: 'Sharing',
        component: () => import('@/views/reports/Sharing.vue'),
        meta: { title: '数据共享', requiresAuth: true }
      },
      {
        path: 'settings',
        name: 'Settings',
        component: () => import('@/views/Settings.vue'),
        meta: { title: '系统设置', requiresAuth: true }
      }
    ]
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/NotFound.vue'),
    meta: { title: '404' }
  }
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes
})

// 路由守卫
router.beforeEach(async (to, from, next) => {
  const userStore = useUserStore()
  const requiresAuth = to.matched.some(record => record.meta.requiresAuth !== false)

  // 设置页面标题
  if (to.meta.title) {
    document.title = `${to.meta.title} - 课程目标达成度计算系统`
  }

  // 记录页面访问日志
  logPageView(to, from)

  // 需要认证但未登录
  if (requiresAuth && !userStore.token) {
    routerLogger.warn('未授权访问', { path: to.path, redirect: to.fullPath })
    ElMessage.warning('请先登录')
    next({
      path: '/login',
      query: { redirect: to.fullPath }
    })
    return
  }

  // 有 token 但没有 userInfo（页面刷新场景），先恢复用户信息
  if (userStore.token && !userStore.userInfo) {
    try {
      await userStore.getUserInfo()
    } catch (e) {
      // token 无效，清除并跳转登录
      userStore.token = ''
      next({ path: '/login', query: { redirect: to.fullPath } })
      return
    }
  }

  if (to.path === '/login' && userStore.token) {
    routerLogger.info('已登录用户访问登录页，重定向到首页')
    next('/dashboard')
  } else {
    next()
  }
})

// 路由错误处理
router.onError((error) => {
  routerLogger.error('路由错误', error)
  ElMessage.error('页面加载失败')
})

export default router
