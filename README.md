# 接口自动化测试平台

基于 **Vue 3 + FastAPI** 构建的接口自动化测试平台，支持可视化用例编辑、实时执行监控和数据驱动测试。

## 项目架构

### 技术栈

**后端：**
- FastAPI - 现代化Python Web框架
- SQLAlchemy - ORM框架
- PostgreSQL - 关系型数据库
- Uvicorn - ASGI服务器
- APScheduler - 定时任务调度

**前端：**
- Vue 3 - 渐进式JavaScript框架
- TypeScript - 类型安全
- Element Plus - UI组件库
- Vite - 前端构建工具
- Pinia - 状态管理
- Vue Router - 路由管理

**部署：**
- Nginx - 反向代理和静态文件服务
- Gunicorn - WSGI服务器

## 项目结构

```
apiAutoTest/
├── backend/                    # FastAPI后端
│   ├── app/
│   │   ├── main.py            # 应用入口
│   │   ├── config.py          # 配置管理
│   │   ├── core/              # 核心模块
│   │   ├── models/            # 数据模型
│   │   ├── schemas/           # Pydantic schemas
│   │   ├── api/               # API路由
│   │   ├── services/          # 业务逻辑
│   │   └── utils/             # 工具函数
│   ├── requirements.txt       # Python依赖
│   └── .env.example           # 环境变量示例
│
├── frontend/                   # Vue 3前端
│   ├── src/
│   │   ├── main.ts            # 应用入口
│   │   ├── App.vue            # 根组件
│   │   ├── api/               # API封装
│   │   ├── components/        # 公共组件
│   │   ├── views/             # 页面视图
│   │   ├── router/            # 路由配置
│   │   └── store/             # Pinia状态
│   ├── package.json           # npm依赖
│   └── vite.config.ts         # Vite配置
│
└── deployment/                 # 部署配置
    └── nginx/                 # Nginx配置
```

## 快速开始

### 后端启动

```bash
# 进入后端目录
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，配置数据库等信息

# 运行开发服务器
uvicorn app.main:app --reload --port 8000
```

后端API文档：http://localhost:8000/api/docs

### 前端启动

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 运行开发服务器
npm run dev
```

前端访问地址：http://localhost:5173

## 核心功能

### 已实现
- ✅ 用户登录系统
- ✅ 项目管理
- ✅ 环境配置
- ✅ 接口管理
- ✅ 用例管理
- ✅ 测试执行
- ✅ 测试报告
- ✅ 定时任务

### 开发中
- 🚧 数据库完整实现
- 🚧 JWT认证
- 🚧 密码加密
- 🚧 测试执行引擎
- 🚧 WebSocket实时推送
- 🚧 变量提取和断言
- 🚧 定时任务调度

## 开发计划

- [ ] 第一阶段：项目初始化 ✅
- [ ] 第二阶段：后端开发（进行中）
- [ ] 第三阶段：前端开发（进行中）
- [ ] 第四阶段：联调测试
- [ ] 第五阶段：部署上线

## 贡献指南

欢迎提交Issue和Pull Request！

## 许可证

MIT License
