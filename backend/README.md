# SmartAgriculture Backend

智慧农业管理系统后端服务

## 技术栈

- Python 3.11+
- FastAPI
- SQLAlchemy (async)
- PostgreSQL + TimescaleDB
- Redis

## 开发环境设置

### 1. 创建虚拟环境

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
.\venv\Scripts\activate  # Windows
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件配置数据库连接等
```

### 4. 启动开发服务器

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API 文档

启动服务后访问:
- Swagger UI: http://localhost:8000/api/v1/docs
- ReDoc: http://localhost:8000/api/v1/redoc

## 项目结构

```
backend/
├── app/
│   ├── api/           # API路由
│   ├── core/          # 核心配置
│   ├── models/        # 数据库模型
│   ├── schemas/       # Pydantic模型
│   ├── services/      # 业务逻辑
│   ├── sensors/       # 传感器接口
│   └── main.py        # 应用入口
├── alembic/           # 数据库迁移
├── requirements.txt   # 依赖
└── alembic.ini        # Alembic配置
```
