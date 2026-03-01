# 后端部署说明

## 启动方式

### 方式1: 使用启动脚本（推荐）
```bash
cd backend
./start.sh
```

### 方式2: 直接使用 uvicorn
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## 配置说明

### 端口配置
默认端口：`8000`
如需修改端口，修改 `start.sh` 中的 `PORT` 变量或直接指定：
```bash
uvicorn app.main:app --host 0.0.0.0 --port 你的端口
```

### 外部访问
- 后端已配置监听 `0.0.0.0`，允许外部访问
- 查看本机IP：`ifconfig` (Mac/Linux) 或 `ipconfig` (Windows)
- 防火墙需要开放对应的端口

### CORS配置
已配置允许所有来源访问（`*`），如需限制，修改 `app/core/config.py` 中的 `CORS_ORIGINS`

## 初始化超级管理员

### 方法1: 使用API创建
启动后端后，访问 `http://你的IP:8000/api/v1/docs`

使用 `POST /api/v1/auth/register` 注册用户，然后手动修改数据库：
```python
# 在 Python 交互式环境中
from app.core.database import async_session
from app.models.user import User, UserRole
from app.core.security import get_password_hash

# 获取数据库会话并更新用户角色
```

### 方法2: 使用脚本初始化（推荐）
创建 `init_superadmin.py`:
```python
import asyncio
from app.core.database import async_session
from app.models.user import User, UserRole
from app.core.security import get_password_hash

async def create_superadmin():
    async with async_session() as db:
        # 检查是否已存在超级管理员
        from sqlalchemy import select
        result = await db.execute(select(User).where(User.role == UserRole.SUPERADMIN))
        if result.scalar_one_or_none():
            print("超级管理员已存在")
            return

        # 创建超级管理员
        superadmin = User(
            username="admin",
            email="admin@example.com",
            hashed_password=get_password_hash("admin123"),
            full_name="超级管理员",
            role=UserRole.SUPERADMIN,
            is_active=True
        )
        db.add(superadmin)
        await db.commit()
        print("超级管理员创建成功!")
        print("用户名: admin")
        print("密码: admin123")

asyncio.run(create_superadmin())
```

运行：`python init_superadmin.py`

## 环境变量

创建 `.env` 文件（可选）：
```
SECRET_KEY=your-secret-key-change-in-production-min-32-characters
DATABASE_URL=sqlite+aiosqlite:///./smartagriculture.db
```

## API端点

- 基础路径: `/api/v1`
- API文档: `/api/v1/docs`
- 健康检查: `/health`

## 超级管理员专用API

- `/api/v1/superadmin/dashboard` - 仪表盘统计
- `/api/v1/superadmin/users` - 用户管理
- `/api/v1/superadmin/users/{id}/role` - 修改用户角色
- `/api/v1/superadmin/users/{id}/status` - 启用/禁用用户
- `/api/v1/superadmin/farms` - 农场管理
- `/api/v1/superadmin/devices` - 设备管理
- `/api/v1/superadmin/alerts` - 告警管理
