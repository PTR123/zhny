# SmartAgriculture Frontend

智慧农业管理系统前端

## 技术栈

- Vue 3
- TypeScript
- Vite
- Element Plus
- Pinia
- Vue Router
- ECharts
- Axios

## 开发环境设置

### 1. 安装依赖

```bash
npm install
# or
pnpm install
```

### 2. 启动开发服务器

```bash
npm run dev
```

访问 http://localhost:5173

### 3. 构建生产版本

```bash
npm run build
```

## 项目结构

```
frontend/
├── src/
│   ├── api/           # API接口
│   ├── assets/        # 静态资源
│   ├── components/    # 公共组件
│   ├── router/        # 路由配置
│   ├── stores/        # 状态管理
│   ├── utils/         # 工具函数
│   ├── views/         # 页面组件
│   ├── App.vue        # 根组件
│   └── main.ts        # 入口文件
├── public/            # 公共资源
├── index.html         # HTML模板
├── vite.config.ts     # Vite配置
└── tsconfig.json      # TypeScript配置
```

## 环境变量

创建 `.env.local` 文件配置本地环境:

```
VITE_API_BASE_URL=/api/v1
```
