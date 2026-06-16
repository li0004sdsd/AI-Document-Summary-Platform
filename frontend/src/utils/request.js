import axios from 'axios'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'
import router from '@/router'

const request = axios.create({
  baseURL: '/api',
  timeout: 120000
})

request.interceptors.request.use(
  config => {
    const userStore = useUserStore()
    if (userStore.token) {
      config.headers['Authorization'] = `Token ${userStore.token}`
    }
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

request.interceptors.response.use(
  response => {
    return response.data
  },
  error => {
    const userStore = useUserStore()
    
    if (error.response) {
      if (error.response.status === 401) {
        userStore.logout()
        router.push('/login')
        ElMessage.error('登录已过期，请重新登录')
      } else if (error.response.status === 403) {
        ElMessage.error(error.response.data.error || '没有权限访问')
      } else if (error.response.status === 400) {
        const data = error.response.data
        if (typeof data === 'object') {
          const messages = Object.values(data).flat()
          ElMessage.error(messages[0] || '请求错误')
        } else {
          ElMessage.error(data || '请求错误')
        }
      } else if (error.response.status === 500) {
        ElMessage.error(error.response.data.error || '服务器错误')
      } else {
        ElMessage.error('请求失败')
      }
    } else {
      ElMessage.error('网络连接失败')
    }
    
    return Promise.reject(error)
  }
)

export default request
