// 调试版本 - 逐步加载，便于定位问题
console.log('=== 开始加载 main.js ===')

// 1. 测试基础导入
console.log('步骤1: 测试基础导入...')
try {
  const { createApp } = await import('vue')
  console.log('✓ Vue 导入成功')
  
  // 2. 测试其他导入
  console.log('步骤2: 测试其他依赖...')
  const { createPinia } = await import('pinia')
  const ElementPlus = await import('element-plus')
  await import('element-plus/dist/index.css')
  const ElementPlusIconsVue = await import('@element-plus/icons-vue')
  const App = await import('./App.vue')
  const router = await import('./router/index')
  await import('./styles/main.scss')
  
  console.log('✓ 所有模块导入成功')
  
  // 3. 创建应用
  console.log('步骤3: 创建应用实例...')
  const app = createApp(App.default)
  console.log('✓ 应用实例已创建')
  
  // 4. 注册插件
  console.log('步骤4: 注册插件...')
  app.use(createPinia())
  app.use(router.default)
  app.use(ElementPlus.default)
  
  // 注册图标
  for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
    app.component(key, component)
  }
  console.log('✓ 插件注册完成')
  
  // 5. 挂载
  console.log('步骤5: 挂载应用...')
  app.mount('#app')
  console.log('✓ 应用挂载成功！')
  
} catch (error) {
  console.error('✗ 加载失败:', error)
  console.error('错误详情:', {
    message: error.message,
    stack: error.stack,
    name: error.name
  })
  
  // 显示错误信息
  const appElement = document.getElementById('app')
  if (appElement) {
    appElement.innerHTML = `
      <div style="padding: 40px; font-family: monospace; background: #fff3cd; border: 2px solid #ffc107; border-radius: 4px; margin: 20px;">
        <h2 style="color: #856404;">❌ 应用加载失败</h2>
        <p><strong>错误:</strong> ${error.message}</p>
        <p><strong>类型:</strong> ${error.name}</p>
        <details style="margin-top: 20px;">
          <summary>错误堆栈</summary>
          <pre style="background: #f8f9fa; padding: 10px; overflow: auto;">${error.stack}</pre>
        </details>
      </div>
    `
  }
}

