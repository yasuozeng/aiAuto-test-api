"""
报告管理API
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db

router = APIRouter()


@router.get("/", summary="获取报告列表")
async def get_reports(db: Session = Depends(get_db)):
    """获取报告列表"""
    return {"code": 0, "message": "success", "data": {"items": []}}


@router.get("/{report_id}", summary="获取报告详情")
async def get_report(report_id: int, db: Session = Depends(get_db)):
    """获取报告详情"""
    return {"code": 0, "message": "success", "data": {}}


@router.get("/{report_id}/results", summary="获取报告结果")
async def get_report_results(report_id: int, db: Session = Depends(get_db)):
    """获取报告结果详情"""
    return {"code": 0, "message": "success", "data": {"items": []}}


@router.delete("/{report_id}", summary="删除报告")
async def delete_report(report_id: int, db: Session = Depends(get_db)):
    """删除报告"""
    return {"code": 0, "message": "删除成功"}
