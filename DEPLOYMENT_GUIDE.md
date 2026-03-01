# 前后端分离部署指南

## 概述

已将智慧农业管理系统配置为前后端分离架构：
- **后端**：运行在你自己的设备上，监听 `0.0.0.0:8000`
- **Web前端**：通过API连接到后端服务
- **移动端**：通过API连接到后端服务
- **后台管理**：超级管理员专用管理界面

---

## 一、后端部署

### 1.1 启动后端服务

```bash
cd backend
./start.sh
```

启动后会显示你的本机IP，例如：
```
监听地址: 0.0.0.0:8000
本机IP: 192.168.1.100
访问地址: http://192.168.1.100:8000
API文档: http://192.168.1.100:8000/api/v1/docs
```

### 1.2 创建超级管理员

```bash
cd backend
python init_superadmin.py
```

按照提示输入用户信息，或使用默认值：
- 用户名：`admin`
- 邮箱：`admin@example.com`
- 密码：`admin123`

### 1.3 防火墙配置

确保防火墙开放8000端口：

**Mac:**
```bash
# 查看防火墙状态
sudo /usr/libexec/ApplicationFirewall/socketfilterfw --getglobalstate

# 添加规则允许8000端口
sudo /usr/libexec/ApplicationFirewall/socketfilterfw --add /usr/bin/python3
```

**Linux:**
```bash
sudo ufw allow 8000
```

---

## 二、Web前端配置

### 2.1 配置后端地址

编辑 `.env` 文件（frontend目录下）：
```bash
VITE_API_BASE_URL=http://你的设备IP:8000/api/v1
```

或直接修改启动命令：
```bash
cd frontend
VITE_API_BASE_URL=http://192.168.1.100:8000/api/v1 npm run dev
```

### 2.2 启动Web前端

```bash
cd frontend
npm install
npm run dev
```

### 2.3 访问超级管理员功能

1. 登录系统（使用超级管理员账号）
2. 侧边栏会出现"系统管理"菜单（仅超级管理员可见）
3. 包含两个页面：
   - 管理仪表盘：系统统计数据
   - 用户管理：查看和管理所有用户

---

## 三、移动端配置

### 3.1 方法1：修改代码中的默认URL

编辑 `mobile/lib/config/app_config.dart`，修改 `defaultValue`：
```dart
static const String baseUrl = String.fromEnvironment(
  'API_BASE_URL',
  defaultValue: 'http://192.168.1.100:8000/api/v1', // 修改这里
);
```

### 3.2 方法2：使用环境变量（推荐）

构建时指定API地址：

**Android:**
```bash
flutter build apk --dart-define=API_BASE_URL=http://192.168.1.100:8000/api/v1
```

**iOS:**
```bash
flutter build ios --dart-define=API_BASE_URL=http://192.168.1.100:8000/api/v1
```

### 3.3 开发调试

**Android模拟器：**
使用默认的 `http://10.0.2.2:8000/api/v1`（10.0.2.2指向宿主机）

**真机：**
确保手机和后端设备在同一局域网，修改为实际IP地址

---

## 四、内网穿透（可选）

如果需要从外网访问，可以使用以下工具：

### 4.1 使用 frp

**服务端（有公网IP的设备）：**
```ini
[common]
bind_port = 7000

[vhost_http]
type = http
custom_domains = your-domain.com
```

**客户端（你的设备）：**
```ini
[common]
server_addr = 你的服务器IP
server_port = 7000

[smartagriculture]
type = http
local_ip = 127.0.0.1
local_port = 8000
subdomain = smartagriculture
```

### 4.2 使用 ngrok

```bash
ngrok http 8000
```

会生成一个临时公网地址，例如：`https://abc123.ngrok.io`

### 4.3 使用 Cloudflare Tunnel

```bash
cloudflared tunnel --url http://localhost:8000
```

---

## 五、系统架构图

```
┌─────────────────────────────────────────────────────┐
│                   前端应用层                        │
├─────────────────────────────────────────────────────┤
│  Web浏览器 (Vue3)   │  Android App (Flutter)        │
│  http://你的设备IP:5173    │  已安装的APK              │
└─────────────┬───────────────────────┬──────────────┘
              │                       │
              ▼                       ▼
┌─────────────────────────────────────────────────────┐
│                   网络层 (局域网)                   │
├─────────────────────────────────────────────────────┤
│  WiFi路由器 / 局域网                                │
└─────────────┬───────────────────────┬──────────────┘
              │                       │
              ▼                       ▼
┌─────────────────────────────────────────────────────┐
│              后端服务 (你的设备)                     │
├─────────────────────────────────────────────────────┤
│  FastAPI (0.0.0.0:8000)                             │
│  ├─ /api/v1/... (普通用户API)                      │
│  ├─ /api/v1/superadmin/... (超级管理员API)          │
│  └─ /api/v1/docs (API文档)                         │
└─────────────┬───────────────────────┬──────────────┘
              │                       │
              ▼                       ▼
┌─────────────────────────────────────────────────────┐
│                   数据层                            │
├─────────────────────────────────────────────────────┤
│  SQLite (开发) / PostgreSQL + TimescaleDB (生产)    │
└─────────────────────────────────────────────────────┘
```

---

## 六、超级管理员功能

### 6.1 用户角色

| 角色 | 权限 |
|------|------|
| `superadmin` | 拥有所有权限，可管理系统所有用户 |
| `admin` | 可管理本农场用户和设备 |
| `manager` | 可管理农场日常运营 |
| `user` | 普通用户，只能查看自己相关数据 |

### 6.2 超级管理员专用API

- `GET /api/v1/superadmin/dashboard` - 系统统计
- `GET /api/v1/superadmin/users` - 用户列表（支持搜索、筛选）
- `PUT /api/v1/superadmin/users/{id}/role` - 修改用户角色
- `PUT /api/v1/superadmin/users/{id}/status` - 启用/禁用用户
- `GET /api/v1/superadmin/farms` - 所有农场
- `GET /api/v1/superadmin/devices` - 所有设备
- `GET /api/v1/superadmin/alerts` - 所有告警

---

## 七、常见问题

### Q1: 前端无法连接到后端

**检查项：**
1. 后端是否启动：访问 `http://你的设备IP:8000/health`
2. 防火墙是否开放8000端口
3. 前端API配置是否正确
4. 设备是否在同一局域网

### Q2: 移动端无法连接

**解决方法：**
- 模拟器：使用 `10.0.2.2` 代替 `localhost`
- 真机：确保手机和后端在同一WiFi下，使用实际IP

### Q3: 超级管理员菜单不显示

**解决方法：**
1. 确认用户角色是 `superadmin`（不是 `admin`）
2. 退出登录后重新登录
3. 检查浏览器控制台是否有错误

---

## 八、文件变更清单

### 后端
- `backend/app/models/user.py` - 添加 SUPERADMIN 角色
- `backend/app/core/security.py` - 添加权限检查函数
- `backend/app/api/users.py` - 更新权限逻辑
- `backend/app/api/superadmin.py` - 新增超级管理员API
- `backend/app/api/__init__.py` - 注册路由
- `backend/app/core/config.py` - 更新CORS配置
- `backend/start.sh` - 启动脚本（新建）
- `backend/init_superadmin.py` - 初始化脚本（新建）
- `backend/DEPLOYMENT.md` - 部署说明（新建）

### 前端
- `frontend/src/api/admin.ts` - 超级管理员API（新建）
- `frontend/src/views/admin/dashboard.vue` - 管理仪表盘（新建）
- `frontend/src/views/admin/users.vue` - 用户管理（新建）
- `frontend/src/router/index.ts` - 添加管理员路由和权限检查
- `frontend/src/views/layout/index.vue` - 显示管理员菜单

### 移动端
- `mobile/lib/config/app_config.dart` - 支持环境变量配置API地址
