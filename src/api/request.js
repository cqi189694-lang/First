import axios from 'axios'

// 支持环境变量配置，生产/预览环境请设置 VITE_API_BASE，如 http://localhost:8000
const API_BASE = 'http://localhost:3001/api1'
//  import.meta?.env?.VITE_API_BASE 
// 创建 axios 实例
const request = axios.create({
  baseURL: API_BASE,
  timeout: 60000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器
request.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("token")
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    // 可以在这里添加 token 等认证信息
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器
request.interceptors.response.use(
  (response) => {
    return response.data
  },
  (error) => {
    const message = error.response?.data?.detail || error.message || '请求失败'
    // 延迟导入 ElMessage，避免循环依赖
    import('element-plus').then(({ ElMessage }) => {
      ElMessage.error(message)
    }).catch(() => {
      console.error('请求失败:', message)
    })
    return Promise.reject(error)
  }
)

export default request


