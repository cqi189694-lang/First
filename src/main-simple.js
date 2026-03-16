// 简化版入口文件，用于调试
import { createApp } from 'vue'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import App from './App.vue'
import router from './router'

console.log('开始初始化应用...')

const app = createApp(App)

console.log('应用实例已创建')

app.use(ElementPlus)
app.use(router)

console.log('插件已注册')

try {
  app.mount('#app')
  console.log('✓ 应用已成功挂载')
} catch (error) {
  console.error('✗ 应用挂载失败:', error)
  document.getElementById('app').innerHTML = `
    <div style="padding: 40px; text-align: center;">
      <h1>应用启动失败</h1>
      <p>错误: ${error.message}</p>
      <p>请查看控制台获取详细信息</p>
    </div>
  `
}

