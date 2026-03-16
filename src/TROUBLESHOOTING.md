# 空白页问题排查指南

## 问题现象
页面显示"正在加载..."或完全空白，无法正常显示内容。

## 快速排查步骤

### 1. 打开浏览器控制台（最重要！）

按 `F12` 或右键页面选择"检查"，查看 Console 标签页的错误信息。

**关键信息：**
- 红色错误信息
- 黄色警告信息
- 是否有 "✓ 应用已成功挂载" 的日志

### 2. 检查常见错误

#### 错误1：模块找不到
```
Failed to resolve module specifier "xxx"
Cannot find module '@/views/xxx'
```
**解决方法：**
```bash
cd src
npm install
```

#### 错误2：语法错误
```
Unexpected token
Unexpected identifier
```
**解决方法：** 检查对应文件的语法，可能是缺少引号、括号等

#### 错误3：Element Plus 相关错误
```
Cannot read property 'xxx' of undefined
```
**解决方法：**
```bash
npm uninstall element-plus
npm install element-plus@latest
```

### 3. 检查依赖安装

```bash
cd src
npm install
```

确认以下依赖已安装：
- vue
- vue-router
- element-plus
- @element-plus/icons-vue
- axios
- pinia

### 4. 清除缓存并重启

```bash
# 停止服务（Ctrl+C）
cd src
rm -rf node_modules/.vite
npm run dev
```

### 5. 检查文件是否存在

确认以下文件存在：
- `src/main.js`
- `src/App.vue`
- `src/router/index.js`
- `src/views/MistakeList.vue`
- `src/views/Analysis.vue`
- `src/views/Practice.vue`
- `src/views/Profile.vue`
- `src/views/MistakeDetail.vue`

### 6. 检查网络请求

在浏览器开发者工具的 Network 标签页：
- 检查 `main.js` 是否成功加载（状态码 200）
- 检查是否有 404 错误
- 检查是否有 CORS 错误

### 7. 使用简化版本测试

如果问题仍然存在，可以临时使用简化版本：

1. 备份 `main.js`：
```bash
cp src/main.js src/main.js.backup
```

2. 使用简化版本：
```bash
cp src/main-simple.js src/main.js
```

3. 重新启动：
```bash
npm run dev
```

### 8. 检查 Vite 配置

确认 `vite.config.js` 中的路径别名正确：
```javascript
alias: {
  '@': resolve(__dirname, './')
}
```

### 9. 检查端口占用

如果 3000 端口被占用，Vite 会自动使用其他端口，注意查看终端输出。

### 10. 检查 Node.js 版本

确保 Node.js 版本 >= 16：
```bash
node -v
```

## 常见解决方案

### 方案1：完全重新安装
```bash
cd src
rm -rf node_modules package-lock.json
npm install
npm run dev
```

### 方案2：修复 Element Plus 语言包
如果语言包导入失败，可以移除语言包配置：

编辑 `src/main.js`，将：
```javascript
app.use(ElementPlus, { locale: zhCn })
```
改为：
```javascript
app.use(ElementPlus)
```

### 方案3：检查路由配置
确认 `src/router/index.js` 中的组件导入路径正确。

## 获取帮助

如果以上方法都无法解决，请提供：

1. **浏览器控制台的完整错误信息**（截图或复制文本）
2. **终端中 Vite 的启动日志**
3. **Network 标签页中失败的请求详情**
4. **Node.js 版本**：`node -v`
5. **npm 版本**：`npm -v`

## 预期正常输出

当应用正常启动时，浏览器控制台应该显示：
```
开始初始化应用...
✓ 应用实例已创建
✓ 图标组件已注册
✓ Pinia 已注册
✓ 路由已注册
✓ Element Plus 已注册
✓ 应用已成功挂载到 #app
```

如果看到这些日志，说明应用已成功启动！

