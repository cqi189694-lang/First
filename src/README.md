# 错题分析与训练系统 - 前端

基于 Vue 3 + Element Plus 的前端应用。

## 功能模块

### 1. 错题管理
- 错题列表（分页、筛选、搜索）
- 创建错题
- 错题详情查看
- 一键分析错题

### 2. 错题分析
- AI智能分析错题
- 显示分析结果（知识点、错误类型、详细分析、置信度）
- 快速分析功能

### 3. 训练推荐
- 根据错题和学生画像推荐训练题目
- 显示推荐题目的难度和知识点
- 支持自定义推荐数量

### 4. 学生画像
- 查看学生在各知识点的掌握度
- 更新学生掌握度
- 掌握度可视化展示

## 安装和运行

### 安装依赖

```bash
cd src
npm install
```

### 开发环境运行

```bash
npm run dev
```

访问 http://localhost:3000

### 构建生产版本

```bash
npm run build
```

## 项目结构

```
src/
├── api/              # API接口封装
│   ├── request.js    # axios配置
│   ├── mistake.js    # 错题相关接口
│   ├── analyze.js    # 分析相关接口
│   ├── practice.js   # 训练推荐接口
│   └── profile.js    # 学生画像接口
├── router/           # 路由配置
│   └── index.js
├── views/            # 页面组件
│   ├── MistakeList.vue      # 错题列表
│   ├── MistakeDetail.vue    # 错题详情
│   ├── Analysis.vue         # 错题分析
│   ├── Practice.vue         # 训练推荐
│   └── Profile.vue          # 学生画像
├── styles/           # 样式文件
│   └── main.scss
├── App.vue           # 根组件
├── main.js           # 入口文件
├── index.html        # HTML模板
├── vite.config.js    # Vite配置
└── package.json      # 项目配置
```

## API配置

前端通过代理访问后端API，配置在 `vite.config.js` 中：

```javascript
proxy: {
  '/api': {
    target: 'http://localhost:8000',
    changeOrigin: true,
    rewrite: (path) => path.replace(/^\/api/, '')
  }
}
```

确保后端服务运行在 http://localhost:8000

## 技术栈

- Vue 3 - 渐进式JavaScript框架
- Vue Router - 路由管理
- Pinia - 状态管理
- Element Plus - UI组件库
- Axios - HTTP客户端
- Vite - 构建工具
- Sass - CSS预处理器

