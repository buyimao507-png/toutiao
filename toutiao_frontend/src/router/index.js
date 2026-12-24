import { createRouter, createWebHistory } from 'vue-router'
import { showToast } from 'vant'

const routes = [
  { path: '/', redirect: '/home' },
  { path: '/login', name: 'Login', component: () => import('../views/Login.vue'), meta: { title: '登录', public: true } },
  { path: '/register', name: 'Register', component: () => import('../views/Register.vue'), meta: { title: '注册', public: true } },
  { path: '/home', name: 'Home', component: () => import('../views/Home.vue'), meta: { title: '新闻资讯', keepAlive: true } },
  { path: '/news/detail/:id', name: 'NewsDetail', component: () => import('../views/NewsDetail.vue'), meta: { title: '新闻详情' } },
  { path: '/history', name: 'History', component: () => import('../views/History.vue'), meta: { title: '浏览历史', requiresAuth: true } },
  { path: '/favorite', name: 'Favorite', component: () => import('../views/Favorite.vue'), meta: { title: '我的收藏', requiresAuth: true } },
  { path: '/category', name: 'Category', component: () => import('../views/Category.vue'), meta: { title: '分类', keepAlive: true } },
  { path: '/aichat', name: 'AIChat', component: () => import('../views/AIChat.vue'), meta: { title: 'AI问答', keepAlive: true, requiresAuth: true } },
  { path: '/my', name: 'My', component: () => import('../views/My.vue'), meta: { title: '我的', keepAlive: true } },
  { path: '/profile', name: 'Profile', component: () => import('../views/Profile.vue'), meta: { title: '个人信息', requiresAuth: true } },
  { path: '/settings', name: 'Settings', component: () => import('../views/Settings.vue'), meta: { title: '设置' } },
  { path: '/search', name: 'Search', component: () => import('../views/Search.vue'), meta: { title: '搜索' } },
  { path: '/notification', name: 'Notification', component: () => import('../views/Notification.vue'), meta: { title: '消息通知', requiresAuth: true } },
  { path: '/:pathMatch(.*)*', name: 'NotFound', component: () => import('../views/NotFound.vue'), meta: { title: '页面不存在' } },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 }
  },
})

router.beforeEach((to, from, next) => {
  document.title = to.meta.title || '新闻资讯'
  const raw = localStorage.getItem('user-store')
  let token = ''
  try {
    const parsed = raw ? JSON.parse(raw) : null
    token = parsed?.token || parsed?.state?.token || ''
  } catch {
    token = ''
  }
  if (to.meta.requiresAuth && !token) {
    showToast('请先登录')
    next({ path: '/login', query: { redirect: to.fullPath } })
    return
  }
  next()
})

export default router
