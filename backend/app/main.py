"""
FastAPI应用入口文件
接口自动化测试平台后端主程序
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from app.config import settings
from app.core.database import Base, engine
from app.api import auth, projects, environments, apis, test_cases, test_executions, reports, schedules

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时
    logger.info("正在启动API自动化测试平台...")
    logger.info(f"环境: {settings.ENV}")
    logger.info(f"数据库: {settings.DATABASE_URL}")

    # 创建数据库表
    # Base.metadata.create_all(bind=engine)

    yield

    # 关闭时
    logger.info("正在关闭API自动化测试平台...")


# 创建FastAPI应用
app = FastAPI(
    title="API自动化测试平台",
    description="基于FastAPI + Vue 3的接口自动化测试平台",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    lifespan=lifespan
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOW_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 注册路由
app.include_router(auth.router, prefix="/api/v1/auth", tags=["认证"])
app.include_router(projects.router, prefix="/api/v1/projects", tags=["项目管理"])
app.include_router(environments.router, prefix="/api/v1/environments", tags=["环境管理"])
app.include_router(apis.router, prefix="/api/v1/apis", tags=["接口管理"])
app.include_router(test_cases.router, prefix="/api/v1/test-cases", tags=["用例管理"])
app.include_router(test_executions.router, prefix="/api/v1/test-executions", tags=["测试执行"])
app.include_router(reports.router, prefix="/api/v1/reports", tags=["报告管理"])
app.include_router(schedules.router, prefix="/api/v1/schedules", tags=["定时任务"])


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "API自动化测试平台",
        "version": "1.0.0",
        "docs": "/api/docs"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
