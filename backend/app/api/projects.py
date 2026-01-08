"""
项目管理API
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.schemas.project import ProjectCreate, ProjectResponse
from app.services.project_service import ProjectService

router = APIRouter()


@router.get("/", summary="获取项目列表")
async def get_projects(
    page: int = 1,
    size: int = 20,
    keyword: str = None,
    db: Session = Depends(get_db)
):
    """获取项目列表"""
    # TODO: 实现分页查询
    return {
        "code": 0,
        "message": "success",
        "data": {
            "items": [],
            "total": 0,
            "page": page,
            "size": size
        }
    }


@router.post("/", summary="创建项目")
async def create_project(project: ProjectCreate, db: Session = Depends(get_db)):
    """创建项目"""
    # TODO: 实现创建逻辑
    return {
        "code": 0,
        "message": "创建成功",
        "data": {}
    }


@router.get("/{project_id}", summary="获取项目详情")
async def get_project(project_id: int, db: Session = Depends(get_db)):
    """获取项目详情"""
    # TODO: 实现查询逻辑
    return {
        "code": 0,
        "message": "success",
        "data": {}
    }


@router.put("/{project_id}", summary="更新项目")
async def update_project(project_id: int, db: Session = Depends(get_db)):
    """更新项目"""
    # TODO: 实现更新逻辑
    return {
        "code": 0,
        "message": "更新成功",
        "data": {}
    }


@router.delete("/{project_id}", summary="删除项目")
async def delete_project(project_id: int, db: Session = Depends(get_db)):
    """删除项目"""
    # TODO: 实现删除逻辑
    return {
        "code": 0,
        "message": "删除成功"
    }
