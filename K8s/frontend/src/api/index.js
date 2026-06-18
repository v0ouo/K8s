import axios from 'axios'
import { useUserStore } from '@/stores/user'
import router from '@/router'
import { ElMessage } from 'element-plus'

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 5000
})

// 【請求攔截器】：發送 API 前自動夾帶 Token
api.interceptors.request.use(config => {
  const userStore = useUserStore()
  if (userStore.token) {
    config.headers.Authorization = `Bearer ${userStore.token}`
  }
  return config
})

// 【響應攔截器】：攔截後端回傳的錯誤
api.interceptors.response.use(
  response => response,
  error => {
    if (error.response && error.response.status === 401) {
      
      // 👇 【加入這段判斷】：如果錯誤是來自登入 API，直接略過全域處理
      if (error.config.url.includes('/users/login')) {
        return Promise.reject(error)
      }

      // 如果是其他 API (例如撈任務) 發生 401，才執行登出與提示
      const userStore = useUserStore()
      userStore.logout()
      import('element-plus').then(({ ElMessage }) => {
        ElMessage.error('登入憑證無效或已過期，請重新登入！')
      })
      router.push('/login')
    }
    return Promise.reject(error)
  }
)

export default api