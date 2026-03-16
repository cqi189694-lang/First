# 前端调试指南

## 空白页问题排查

如果打开页面是空白的，请按以下步骤排查：

### 1. 检查浏览器控制台

按 `F12` 打开开发者工具，查看 Console 标签页是否有错误信息。

常见错误：

#### 错误1：模块导入失败
```
Failed to resolve module specifier "xxx"
```
**解决方法**：重新安装依赖
```bash
cd src
rm -rf node_modules package-lock.json
npm install
```

#### 错误2：找不到模块
```
Cannot find module '@/views/xxx'
```
**解决方法**：检查文件路径是否正确，确保所有文件都存在

#### 错误3：语法错误
```
Unexpected token
```
**解决方法**：检查对应文件的语法，可能是缺少引号、括号等

### 2. 检查网络请求

在开发者工具的 Network 标签页中：
- 检查 `main.js` 是否成功加载（状态码应该是 200）
- 检查是否有 404 错误

### 3. 检查依赖安装

确认所有依赖已正确安装：

```bash
cd src
npm install
```

检查 `node_modules` 目录是否存在，并且包含：
- vue
- vue-router
- element-plus
- axios
- pinia

### 4. 清除缓存并重启

```bash
# 停止当前服务（Ctrl+C）
# 清除缓存
rm -rf node_modules/.vite
# 重新启动
npm run dev
```

### 5. 检查 Vite 配置

确认 `vite.config.js` 中的路径别名配置正确：

```javascript
alias: {
  '@': resolve(__dirname, './')
}
```

### 6. 简化测试

创建一个最简单的测试页面来验证基础功能：

创建 `src/test.vue`：
```vue
<template>
  <div>测试页面</div>
</template>
```

在 `router/index.js` 中添加测试路由：
```javascript
{
  path: '/test',
  component: () => import('@/test.vue')
}
```

访问 http://localhost:3000/test 查看是否能正常显示。

### 7. 检查 Element Plus 版本兼容性

如果 Element Plus 相关错误，尝试：

```bash
npm uninstall element-plus
npm install element-plus@latest
```

### 8. 检查浏览器兼容性

确保使用现代浏览器：
- Chrome 90+
- Firefox 88+
- Edge 90+
- Safari 14+

### 9. 查看 Vite 输出

在终端查看 Vite 的启动输出，应该看到：

```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:3000/
  ➜  Network: use --host to expose
```

如果有错误，会在终端显示。

### 10. 常见问题解决

#### 问题：页面一直显示"正在加载..."
**原因**：JavaScript 执行失败
**解决**：检查控制台错误，通常是导入问题

#### 问题：页面空白，控制台无错误
**原因**：可能是 CSS 样式问题或组件未正确渲染
**解决**：检查是否有 CSS 冲突，尝试禁用浏览器扩展

#### 问题：路由跳转不工作
**原因**：路由配置问题
**解决**：检查 `router/index.js` 配置是否正确

## 快速修复命令

```bash
# 1. 清理并重新安装
cd src
rm -rf node_modules package-lock.json
npm install

# 2. 清除 Vite 缓存
rm -rf node_modules/.vite

# 3. 重新启动
npm run dev
```

## 获取帮助

如果以上方法都无法解决，请提供以下信息：

1. 浏览器控制台的完整错误信息
2. 终端中 Vite 的启动日志
3. Network 标签页中失败的请求详情
4. 使用的 Node.js 版本（`node -v`）
5. 使用的 npm 版本（`npm -v`）

