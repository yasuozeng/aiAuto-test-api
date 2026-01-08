# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 交流语言

**使用中文与用户交流**。所有回复、说明和文档都应使用中文。

## 项目概览

这是一个基于 **Vue 3 + FastAPI** 构建的接口自动化测试平台，支持可视化用例编辑、实时执行监控和数据驱动测试。

## 项目结构

### 整体架构

```
apiAutoTest/
├── backend/                    # FastAPI后端（Python）
│   ├── app/
│   │   ├── main.py            # 应用入口，FastAPI实例创建和路由注册
│   │   ├── config.py          # 配置管理（使用pydantic-settings）
│   │   ├── core/              # 核心模块（数据库连接等）
│   │   ├── models/            # SQLAlchemy ORM模型
│   │   ├── schemas/           # Pydantic数据模型
│   │   ├── api/               # API路由模块
│   │   ├── services/          # 业务逻辑服务层
│   │   └── utils/             # 工具函数
│   ├── requirements.txt       # Python依赖
│   └── .env.example           # 环境变量示例
│
├── frontend/                   # Vue 3前端（TypeScript + Vite）
│   ├── src/
│   │   ├── main.ts            # 应用入口
│   │   ├── App.vue            # 根组件
│   │   ├── router/            # 路由配置（包含认证守卫）
│   │   ├── views/             # 页面组件
│   │   ├── components/        # 公共组件
│   │   ├── api/               # API封装
│   │   └── store/             # Pinia状态管理
│   ├── package.json           # npm依赖
│   └── vite.config.ts         # Vite配置
│
└── README.md                  # 项目说明文档
```

### 后端架构

**关键设计：**
- 使用 SQLAlchemy ORM + PostgreSQL
- 依赖注入：通过 `get_db()` 函数提供数据库会话
- CORS 已配置，允许前端（localhost:5173）访问
- JWT 认证（Token 有效期：7天）
- 所有 API 路由前缀：`/api/v1/`

**API 路由组织：**
- `/api/v1/auth` - 用户认证
- `/api/v1/projects` - 项目管理
- `/api/v1/environments` - 环境配置
- `/api/v1/apis` - 接口管理
- `/api/v1/test-cases` - 测试用例
- `/api/v1/test-executions` - 测试执行
- `/api/v1/reports` - 测试报告
- `/api/v1/schedules` - 定时任务

### 前端架构

**技术栈：** Vue 3 + TypeScript + Element Plus + Pinia + Vue Router + Vite

**Vite 配置要点：**
- 自动导入：Vue API、Vue Router、Pinia 自动导入
- Element Plus 组件自动注册
- 路径别名：`@` 指向 `src`
- 开发代理：`/api` -> `http://localhost:8000`

**路由结构：**
- `/login` - 登录页
- `/` - 布局页面（包含仪表盘、项目管理等子路由）
- `/dashboard` - 仪表盘（需认证）
- `/projects` - 项目管理
- `/apis` - 接口管理
- `/test-cases` - 用例管理
- `/executions` - 测试执行
- `/reports` - 测试报告

## 常用命令

### 后端（Python + FastAPI）

```bash
cd backend

# 创建虚拟环境（首次）
python -m venv venv
venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，配置数据库等信息

# 运行开发服务器
uvicorn app.main:app --reload --port 8000

# 代码格式化
black app/
flake8 app/

# 运行测试（目前无测试文件）
# pytest
```

后端 API 文档：http://localhost:8000/api/docs

### 前端（Vue 3 + TypeScript）

```bash
cd frontend

# 安装依赖
npm install

# 运行开发服务器
npm run dev

# 构建生产版本
npm run build

# 类型检查
npm run type-check

# 代码检查
npm run lint

# 预览构建结果
npm run preview
```

前端开发服务器：http://localhost:5173

## 环境变量

后端使用 `.env` 文件配置（参考 `.env.example`）：
- `DATABASE_URL` - PostgreSQL 连接字符串
- `SECRET_KEY` - JWT 签名密钥
- `ENV` - 运行环境（development/production）
- `DEBUG` - 调试模式
- `ALLOW_ORIGINS` - 允许的跨域源

## 数据库模型关系

- `User` - 用户表
- `Project` - 项目表（关联 User）
- `Environment` - 环境配置表（关联 Project，CASCADE 删除）
- `API` - 接口表（关联 Project）
- `TestCase` - 测试用例表（关联 Project, API）

## 开发规范

### 任务完成后必须附上证据

每当宣称任务成功完成时，**必须附上具体的证据**，包括但不限于：

- **代码修改**：展示修改的关键代码片段（使用 `Read` 工具读取修改后的内容）
- **文件操作**：使用 `ls` 或 `dir` 命令展示文件已创建/修改
- **测试结果**：展示测试运行的输出结果
- **构建结果**：展示构建成功的命令输出
- **运行结果**：展示程序运行的输出或日志

**示例：**

```
✅ 已完成用户登录功能的实现

证据：
- 修改的文件：src/auth/login.ts
- 关键代码：
  ```typescript
  async function login(username: string, password: string) {
    return await db.users.authenticate(username, password);
  }
  ```
- 测试结果：
  ```
  PASS  src/auth/login.test.ts
  ✓ 登录成功验证 (12ms)
  ✓ 密码错误验证 (5ms)
  ```
```

### 禁止空口宣称

不要仅说"已完成"或"成功"，必须展示客观证据让用户验证结果。