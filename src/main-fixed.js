// 修复版本 - 确保所有导入都正确
import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import App from './App.vue'
import router from './router'
import './styles/main.scss'

// 延迟加载图标，避免阻塞
import('@element-plus/icons-vue').then((ElementPlusIconsVue) => {
  const app = createApp(App)
  
  // 注册图标
  for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
    app.component(key, component)
  }
  
  // 注册插件
  app.use(createPinia())
  app.use(router)
  app.use(ElementPlus)
  
  // 错误处理
  app.config.errorHandler = (err, instance, info) => {
    console.error('Vue Error:', err)
    console.error('Error Info:', info)
  }
  
  // 挂载
  try {
    app.mount('#app')
    console.log('✓ 应用已成功挂载')
  } catch (error) {
    console.error('✗ 应用挂载失败:', error)
    document.getElementById('app').innerHTML = `
      <div style="padding: 40px; text-align: center;">
        <h2>应用启动失败</h2>
        <p>错误: ${error.message}</p>
        <p>请查看控制台获取详细信息</p>
      </div>
    `
  }
}).catch((error) => {
  console.error('加载图标失败:', error)
  // 即使图标加载失败，也继续启动应用
  const app = createApp(App)
  app.use(createPinia())
  app.use(router)
  app.use(ElementPlus)
  
  try {
    app.mount('#app')
    console.log('✓ 应用已成功挂载（无图标）')
  } catch (err) {
    console.error('✗ 应用挂载失败:', err)
  }
})
