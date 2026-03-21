# SmartAgriculture - 智慧农业管理系统

一个基于 Vue 3 + FastAPI 的智慧农业管理系统，支持环境监测、设备控制、数据分析、预警系统和作物管理。

## 功能特性

- **环境监测**: 温度、湿度、土壤湿度、光照、CO2等环境数据的实时监测与历史查询
- **设备控制**: 灌溉、通风、补光、加温等设备的远程控制，支持手动/自动/定时模式
- **数据分析**: 环境数据统计、趋势分析、可视化图表
- **预警系统**: 阈值配置、多渠道通知(短信/邮件/微信)、预警记录管理
- **作物管理**: 作物档案、生长周期跟踪、农事记录、产量统计
- **多租户**: 支持多用户、多农场管理

## 技术栈

### 前端
- Vue 3 + TypeScript
- Vite
- Element Plus
- Pinia (状态管理)
- Vue Router
- ECharts (图表)
- Axios (HTTP请求)

### 后端
- Python 3.11+
- FastAPI
- SQLAlchemy (async)
- PostgreSQL + TimescaleDB (时序数据)
- Redis (缓存)
- JWT (认证)

### 部署
- Docker
- Docker Compose
- Nginx

## 项目结构

```
smartagriculture/
├── frontend/                # 前端项目
│   ├── src/
│   │   ├── api/            # API接口封装
│   │   ├── assets/         # 静态资源
│   │   ├── components/     # 公共组件
│   │   ├── router/         # 路由配置
│   │   ├── stores/         # Pinia状态管理
│   │   ├── utils/          # 工具函数
│   │   └── views/          # 页面组件
│   ├── Dockerfile
│   └── nginx.conf
├── backend/                 # 后端项目
│   ├── app/
│   │   ├── api/            # API路由
│   │   ├── core/           # 核心配置
│   │   ├── models/         # 数据库模型
│   │   ├── schemas/        # Pydantic模型
│   │   ├── sensors/        # 传感器接口
│   │   └── main.py         # 应用入口
│   ├── Dockerfile
│   └── requirements.txt
├── docker/                  # Docker配置
│   └── init-db.sql
├── docker-compose.yml       # 容器编排
├── .env.example             # 环境变量示例
└── README.md
```

## 快速开始

### 方式一: Docker 部署 (推荐)

1. 克隆项目
```bash
git clone https://www.github.com/PTR123/zhny
cd smartagriculture
```

2. 配置环境变量
```bash
cp .env.example .env
# 编辑 .env 文件，修改数据库密码和JWT密钥
```

3. 启动服务
```bash
docker-compose up -d
```

4. 访问系统
- 前端: http://localhost
- API文档: http://localhost:8000/api/v1/docs

### 方式二: 本地开发

#### 后端

1. 创建虚拟环境
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
.\venv\Scripts\activate  # Windows
```

2. 安装依赖
```bash
pip install -r requirements.txt
```

3. 配置环境变量
```bash
cp .env.example .env
# 编辑 .env 文件
```

4. 启动服务
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 前端

1. 安装依赖
```bash
cd frontend
npm install
```

2. 启动开发服务器
```bash
npm run dev
```

3. 访问 http://localhost:5173

## 默认账号

首次运行需要注册账号，或通过API创建管理员账户。

## API 文档

启动后端服务后访问:
- Swagger UI: http://localhost:8000/api/v1/docs
- ReDoc: http://localhost:8000/api/v1/redoc

## 环境变量说明

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| POSTGRES_USER | PostgreSQL用户名 | postgres |
| POSTGRES_PASSWORD | PostgreSQL密码 | postgres |
| POSTGRES_DB | 数据库名 | smartagriculture |
| REDIS_HOST | Redis主机 | localhost |
| SECRET_KEY | JWT密钥 | (需要修改) |
| SENSOR_SIMULATION_ENABLED | 启用传感器模拟 | true |

## 开发计划

- [ ] 完善实时监测页面
- [ ] 完善历史数据查询和导出
- [ ] 完善设备控制功能
- [ ] 添加数据大屏展示
- [ ] 移动端适配
- [ ] 接入真实传感器设备
- [ ] 添加更多数据分析和AI预测功能

## 许可证

MIT License
