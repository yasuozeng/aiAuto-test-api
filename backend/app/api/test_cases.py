"""
测试用例管理API
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db

router = APIRouter()


@router.get("/", summary="获取用例列表")
async def get_test_cases(db: Session = Depends(get_db)):
    """获取用例列表"""
    return {"code": 0, "message": "success", "data": {"items": []}}


@router.post("/", summary="创建用例")
async def create_test_case(db: Session = Depends(get_db)):
    """创建用例"""
    return {"code": 0, "message": "创建成功"}


@router.get("/{case_id}", summary="获取用例详情")
async def get_test_case(case_id: int, db: Session = Depends(get_db)):
    """获取用例详情"""
    return {"code": 0, "message": "success", "data": {}}


@router.put("/{case_id}", summary="更新用例")
async def update_test_case(case_id: int, db: Session = Depends(get_db)):
    """更新用例"""
    return {"code": 0, "message": "更新成功"}


@router.delete("/{case_id}", summary="删除用例")
async def delete_test_case(case_id: int, db: Session = Depends(get_db)):
    """删除用例"""
    return {"code": 0, "message": "删除成功"}


@router.get("/{case_id}/steps", summary="获取用例步骤")
async def get_case_steps(case_id: int, db: Session = Depends(get_db)):
    """获取用例步骤"""
    return {"code": 0, "message": "success", "data": {"items": []}}


@router.post("/{case_id}/steps", summary="添加步骤")
async def add_step(case_id: int, db: Session = Depends(get_db)):
    """添加步骤"""
    return {"code": 0, "message": "添加成功"}
