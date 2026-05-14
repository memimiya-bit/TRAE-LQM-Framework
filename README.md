# LQM 轻量级微服务框架

基于 TRAE MCP 机制的轻量级微服务框架，提供数据库连接、API网关和自动化工作流能力。

## 🚀 快速开始

### 环境要求
- Python 3.10+
- MySQL 8.0+ 或 SQLite
- Node.js 18+ (用于 MCP 服务器)

### 安装依赖

```bash
# 安装 Python 依赖
pip install -r requirements.txt

# 安装 MCP 服务器 (可选，使用内置 SQLite 时不需要)
npx -y @smithery/cli install mysql-mcp-server --client trae
```

### 配置数据库

编辑 `config/.env` 文件：

```env
# 数据库配置
DB_TYPE=sqlite  # 或 mysql
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=lqm_db
```

### 启动服务

```bash
# 启动 API 网关
python main.py

# 服务地址: http://localhost:8000
```

## 🏗️ 架构设计

```
┌─────────────────────────────────────────────────────────────┐
│                    API 网关层                                │
│  FastAPI + Uvicorn + 路由转发 + JWT 鉴权                      │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                    核心业务服务层                             │
│  ┌─────────┬─────────┬─────────┬─────────┬─────────┐       │
│  │用户服务 │订单服务 │产品服务 │物料服务 │任务服务 │       │
│  └─────────┴─────────┴─────────┴─────────┴─────────┘       │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                    数据持久层                                 │
│  MCP 协议 + SQLite/MySQL + 连接池管理                         │
└─────────────────────────────────────────────────────────────┘
```

## 📁 项目结构

```
lqm-framework/
├── api/                    # API 网关层
│   ├── v1/                 # API 版本控制
│   │   ├── users.py        # 用户服务接口
│   │   ├── orders.py       # 订单服务接口
│   │   ├── products.py     # 产品服务接口
│   │   └── tasks.py        # 任务服务接口
│   ├── middleware/         # 中间件
│   │   └── auth.py         # 认证中间件
│   └── router.py           # 路由注册
├── services/               # 核心业务服务层
│   ├── user_service.py     # 用户服务
│   ├── order_service.py    # 订单服务
│   ├── product_service.py  # 产品服务
│   └── task_service.py     # 任务服务
├── data/                   # 数据持久层
│   ├── mcp_client.py       # MCP 客户端
│   ├── database.py         # 数据库连接
│   └── models/             # 数据模型
│       ├── user.py         # 用户模型
│       ├── order.py        # 订单模型
│       ├── product.py      # 产品模型
│       └── task.py         # 任务模型
├── config/                 # 配置文件
│   ├── .env                # 环境变量
│   ├── mcp_config.json     # MCP 服务器配置
│   └── settings.py         # 配置加载
├── utils/                  # 工具函数
│   ├── logger.py           # 日志工具
│   └── response.py         # 统一响应格式
├── main.py                 # 服务入口
└── requirements.txt        # 依赖清单
```

## 🔌 API 接口

### 用户服务
| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /api/v1/users | 获取用户列表 |
| GET | /api/v1/users/{id} | 获取用户详情 |
| POST | /api/v1/users | 创建用户 |
| PUT | /api/v1/users/{id} | 更新用户 |
| DELETE | /api/v1/users/{id} | 删除用户 |

### 订单服务
| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /api/v1/orders | 获取订单列表 |
| GET | /api/v1/orders/{id} | 获取订单详情 |
| POST | /api/v1/orders | 创建订单 |
| PUT | /api/v1/orders/{id} | 更新订单状态 |

### 产品服务
| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /api/v1/products | 获取产品列表 |
| GET | /api/v1/products/{id} | 获取产品详情 |
| POST | /api/v1/products | 创建产品 |
| PUT | /api/v1/products/{id} | 更新产品 |

### 任务服务
| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /api/v1/tasks | 获取任务列表 |
| GET | /api/v1/tasks/{id} | 获取任务详情 |
| POST | /api/v1/tasks | 创建任务 |
| PUT | /api/v1/tasks/{id}/status | 更新任务状态 |

## 🐳 Docker 部署

```bash
# 构建镜像
docker build -t lqm-framework .

# 运行容器
docker run -d -p 8000:8000 --env-file config/.env lqm-framework
```

## 🔒 安全特性

- JWT 认证
- 密码加密存储 (bcrypt)
- SQL 注入防护
- XSS 防护
- 请求速率限制
- CORS 配置

## 📝 开发规范

- 代码风格：PEP 8
- 类型提示：TypeScript 风格
- 提交规范：Conventional Commits
- 测试覆盖：85%+

## 📄 License

MIT License
