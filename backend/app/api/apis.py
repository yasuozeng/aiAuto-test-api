"""
接口管理API
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db

router = APIRouter()


@router.get("/", summary="获取接口列表")
async def get_apis(db: Session = Depends(get_db)):
    """获取接口列表"""
    return {"code": 0, "message": "success", "data": {"items": []}}


@router.post("/", summary="创建接口")
async def create_api(db: Session = Depends(get_db)):
    """创建接口"""
    return {"code": 0, "message": "创建成功"}


@router.get("/{api_id}", summary="获取接口详情")
async def get_api(api_id: int, db: Session = Depends(get_db)):
    """获取接口详情"""
    return {"code": 0, "message": "success", "data": {}}


@router.put("/{api_id}", summary="更新接口")
async def update_api(api_id: int, db: Session = Depends(get_db)):
    """更新接口"""
    return {"code": 0, "message": "更新成功"}


@router.delete("/{api_id}", summary="删除接口")
async def delete_api(api_id: int, db: Session = Depends(get_db)):
    """删除接口"""
    return {"code": 0, "message": "删除成功"}
