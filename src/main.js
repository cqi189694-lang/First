// 主入口文件 - 使用同步导入，避免顶层 await 问题
import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import App from './App.vue'
import router from '@/router/index.js'
import './styles/main.scss'

// 创建应用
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
  console.error('Vue 运行时错误:', err)
  console.error('错误信息:', info)
}

// 挂载应用
try {
  const appElement = document.getElementById('app')
  if (appElement) {
    app.mount(appElement)
  } else {
    throw new Error('找不到 #app 元素，请检查 index.html')
  }
} catch (error) {
  console.error('应用挂载失败:', error)
  
  // 显示错误信息
  const appElement = document.getElementById('app')
  if (appElement) {
    appElement.innerHTML = `
      <div style="padding: 40px; font-family: -apple-system, BlinkMacSystemFont, sans-serif; max-width: 800px; margin: 0 auto; background: #fff; border: 2px solid #f56c6c; border-radius: 8px;">
        <h1 style="color: #f56c6c; margin-bottom: 20px;">⚠️ 应用启动失败</h1>
        <div style="background: #fef0f0; padding: 15px; border-radius: 4px; margin-bottom: 20px;">
          <p style="margin: 10px 0;"><strong>错误类型:</strong> ${error?.name || '未知'}</p>
          <p style="margin: 10px 0;"><strong>错误信息:</strong> ${error?.message || '未知错误'}</p>
        </div>
        <div style="background: #f5f7fa; padding: 15px; border-radius: 4px; margin-bottom: 20px;">
          <h3 style="margin-bottom: 10px;">排查步骤：</h3>
          <ol style="line-height: 2; padding-left: 20px;">
            <li>按 <strong>F12</strong> 打开浏览器控制台，查看详细错误</li>
            <li>确认依赖已安装：<code style="background: #e4e7ed; padding: 2px 6px; border-radius: 3px;">npm install</code></li>
            <li>清除缓存：删除 <code style="background: #e4e7ed; padding: 2px 6px; border-radius: 3px;">node_modules/.vite</code> 目录</li>
            <li>重新启动：<code style="background: #e4e7ed; padding: 2px 6px; border-radius: 3px;">npm run dev</code></li>
          </ol>
        </div>
        <details style="margin-top: 20px;">
          <summary style="cursor: pointer; color: #409eff;">查看错误堆栈</summary>
          <pre style="background: #f5f7fa; padding: 15px; margin-top: 10px; overflow: auto; border-radius: 4px; font-size: 12px;">${error?.stack || '无堆栈信息'}</pre>
        </details>
      </div>
    `
  }
}

