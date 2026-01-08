"""
定时任务管理API
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db

router = APIRouter()


@router.get("/", summary="获取定时任务列表")
async def get_schedules(db: Session = Depends(get_db)):
    """获取定时任务列表"""
    return {"code": 0, "message": "success", "data": {"items": []}}


@router.post("/", summary="创建定时任务")
async def create_schedule(db: Session = Depends(get_db)):
    """创建定时任务"""
    return {"code": 0, "message": "创建成功"}


@router.put("/{schedule_id}", summary="更新定时任务")
async def update_schedule(schedule_id: int, db: Session = Depends(get_db)):
    """更新定时任务"""
    return {"code": 0, "message": "更新成功"}


@router.delete("/{schedule_id}", summary="删除定时任务")
async def delete_schedule(schedule_id: int, db: Session = Depends(get_db)):
    """删除定时任务"""
    return {"code": 0, "message": "删除成功"}


@router.post("/{schedule_id}/toggle", summary="启用/禁用任务")
async def toggle_schedule(schedule_id: int, db: Session = Depends(get_db)):
    """启用或禁用任务"""
    return {"code": 0, "message": "操作成功"}
