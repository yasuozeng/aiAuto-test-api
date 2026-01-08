"""
环境管理API
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db

router = APIRouter()


@router.get("/", summary="获取环境列表")
async def get_environments(db: Session = Depends(get_db)):
    """获取环境列表"""
    return {"code": 0, "message": "success", "data": {"items": []}}


@router.post("/", summary="创建环境")
async def create_environment(db: Session = Depends(get_db)):
    """创建环境"""
    return {"code": 0, "message": "创建成功"}


@router.put("/{env_id}", summary="更新环境")
async def update_environment(env_id: int, db: Session = Depends(get_db)):
    """更新环境"""
    return {"code": 0, "message": "更新成功"}


@router.delete("/{env_id}", summary="删除环境")
async def delete_environment(env_id: int, db: Session = Depends(get_db)):
    """删除环境"""
    return {"code": 0, "message": "删除成功"}
