import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      redirect: '/board'
    },
    {
      path: '/login',
      name: 'login',
      component: () => import('@/views/LoginView.vue')
    },
    {
      path: '/board',
      name: 'board',
      component: () => import('@/views/TaskBoardView.vue'),
      meta: { requiresAuth: true } // 標記此頁面需要登入
    }
  ]
})

// 導航守衛 (每次換頁前都會執行這裡)
router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  
  // 如果前往的頁面需要登入，且沒有 Token
  if (to.meta.requiresAuth && !userStore.token) {
    next('/login')
  } 
  // 如果已經登入，卻想跑去登入頁
  else if (to.path === '/login' && userStore.token) {
    next('/board')
  } 
  // 其他情況正常放行
  else {
    next()
  }
})

export default router