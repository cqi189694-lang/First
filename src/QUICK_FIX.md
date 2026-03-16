# 快速修复指南 - main.js 加载失败

## 问题现象
页面显示"正在加载..."或空白，`main.js` 无法正常加载。

## 立即执行的修复步骤

### 步骤1：检查浏览器控制台（最重要！）

1. 按 `F12` 打开开发者工具
2. 查看 **Console** 标签页
3. 查看 **Network** 标签页，检查 `main.js` 的加载状态

### 步骤2：检查 Vite 服务是否运行

在终端中应该看到：
```
VITE v5.x.x  ready in xxx ms

➜  Local:   http://localhost:3000/
```

如果没有，运行：
```bash
cd src
npm run dev
```

### 步骤3：检查文件路径

确认 `src/main.js` 文件存在，并且 `index.html` 中的路径正确：
```html
<script type="module" src="/main.js"></script>
```

### 步骤4：清除缓存并重启

```bash
cd src
# 停止服务（Ctrl+C）
rm -rf node_modules/.vite
npm run dev
```

### 步骤5：如果仍然失败，使用修复版本

```bash
cd src
# 备份原文件
cp main.js main.js.backup
# 使用修复版本
cp main-fixed.js main.js
# 重新启动
npm run dev
```

## 常见错误及解决方案

### 错误1：Failed to fetch dynamically imported module
**原因**：模块导入失败
**解决**：
```bash
npm install
```

### 错误2：Cannot find module '@/views/xxx'
**原因**：路径别名配置问题
**解决**：检查 `vite.config.js` 中的 alias 配置

### 错误3：Unexpected token
**原因**：语法错误
**解决**：检查对应文件的语法

### 错误4：main.js 返回 404
**原因**：文件不存在或路径错误
**解决**：确认文件在 `src/main.js`

## 验证修复

修复后，浏览器控制台应该显示：
```
🚀 开始加载应用...
📦 导入基础模块...
✓ 基础模块导入成功
🔨 创建应用实例...
✓ 应用实例已创建
🔌 注册插件...
✓ 插件注册完成
📌 挂载应用...
✅ 应用已成功挂载！
```

## 如果问题仍然存在

请提供以下信息：
1. 浏览器控制台的完整错误信息（截图或复制）
2. Network 标签页中 `main.js` 的状态（200/404/500等）
3. 终端中 Vite 的输出信息

