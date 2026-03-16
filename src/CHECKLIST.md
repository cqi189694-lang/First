# 页面只显示"脚本执行成功"问题排查清单

## 问题现象
页面只显示"脚本执行成功!"，没有显示正常的应用界面。

## 可能原因

### 1. 访问了错误的页面
- ❌ 访问了 `http://localhost:3000/test.html`（测试页面）
- ✅ 应该访问 `http://localhost:3000/`（主应用）

### 2. main.js 路径错误
- ❌ `<script src="./main.js">`（相对路径，Vite 不支持）
- ✅ `<script src="/main.js">`（绝对路径，Vite 要求）

### 3. Vite 服务未正确启动
检查终端是否显示：
```
VITE v5.x.x  ready in xxx ms
➜  Local:   http://localhost:3000/
```

## 解决步骤

### 步骤1：确认访问正确的 URL
访问：**http://localhost:3000/** （注意末尾的斜杠）

不要访问：
- ❌ http://localhost:3000/test.html
- ❌ http://localhost:3000/index.html

### 步骤2：检查 index.html 中的脚本路径
确认 `index.html` 中使用：
```html
<script type="module" src="/main.js"></script>
```

**不要使用：**
```html
<script type="module" src="./main.js"></script>  <!-- 错误 -->
```

### 步骤3：检查浏览器控制台
按 `F12` 打开控制台，应该看到：
```
🚀 开始加载应用...
📦 基础模块导入成功
...
✅ 应用已成功挂载！
```

如果没有看到这些日志，说明 `main.js` 没有加载。

### 步骤4：检查 Network 标签页
在开发者工具的 Network 标签页中：
- 查找 `main.js` 请求
- 状态码应该是 **200**
- 如果显示 **404**，说明路径错误

### 步骤5：清除缓存并重启
```bash
cd src
# 停止服务（Ctrl+C）
rm -rf node_modules/.vite
npm run dev
```

## 正确的访问方式

1. **启动 Vite 服务**：
   ```bash
   cd src
   npm run dev
   ```

2. **访问主应用**：
   打开浏览器访问：**http://localhost:3000/**

3. **预期结果**：
   - 看到顶部导航栏（错题管理、错题分析等）
   - 看到错题列表页面
   - 可以正常点击和交互

## 如果仍然只显示"脚本执行成功"

1. 确认你访问的是 `http://localhost:3000/` 而不是其他 URL
2. 检查浏览器控制台的错误信息
3. 确认 `src/main.js` 文件存在
4. 确认 Vite 服务正在运行

