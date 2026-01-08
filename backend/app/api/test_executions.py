"""
测试执行API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.schemas.execution import (
    ExecuteRequest,
    BatchExecuteRequest,
    ExecuteResponse,
    ExecutionProgress,
)
from app.services.execution_service import ExecutionService


router = APIRouter()


@router.post("/execute", summary="执行测试用例")
async def execute_tests(
    request: ExecuteRequest,
    db: Session = Depends(get_db),
) -> ExecuteResponse:
    """
    执行测试用例

    Args:
        request: 执行请求
        db: 数据库会话

    Returns:
        执行响应，包含报告ID和WebSocket连接URL
    """
    try:
        execution_service = ExecutionService(db)

        report = await execution_service.execute_test_cases(
            case_ids=request.case_ids,
            environment_id=request.environment_id,
            execution_name=request.execution_name,
            execution_type="manual",
            created_by=None,  # TODO: 从JWT token获取当前用户
        )

        return ExecuteResponse(
            report_id=report.id,
            status=report.status,
            message=f"测试执行已开始，报告ID: {report.id}",
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"执行失败: {str(e)}")


@router.post("/batch", summary="批量执行测试用例")
async def batch_execute_tests(
    request: BatchExecuteRequest,
    db: Session = Depends(get_db),
) -> ExecuteResponse:
    """
    批量执行项目中的测试用例

    Args:
        request: 批量执行请求
        db: 数据库会话

    Returns:
        执行响应
    """
    try:
        execution_service = ExecutionService(db)

        # TODO: 从项目中获取所有用例
        # 目前先使用传入的配置
        report = await execution_service.execute_test_cases(
            case_ids=[],  # TODO: 从项目获取用例
            environment_id=request.environment_id,
            execution_name=request.execution_name,
            execution_type="manual",
            created_by=None,
        )

        return ExecuteResponse(
            report_id=report.id,
            status=report.status,
            message=f"批量执行已开始，报告ID: {report.id}",
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"批量执行失败: {str(e)}")


@router.post("/{report_id}/stop", summary="停止执行")
async def stop_execution(
    report_id: int,
    db: Session = Depends(get_db),
):
    """
    停止测试执行

    Args:
        report_id: 报告ID
        db: 数据库会话

    Returns:
        停止结果
    """
    try:
        execution_service = ExecutionService(db)
        success = await execution_service.stop_execution(report_id)

        if not success:
            raise HTTPException(status_code=404, detail="报告不存在或无法停止")

        return {"code": 0, "message": "已停止执行", "data": {"report_id": report_id}}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"停止失败: {str(e)}")


@router.get("/{report_id}/progress", summary="获取执行进度")
async def get_progress(
    report_id: int,
    db: Session = Depends(get_db),
):
    """
    获取测试执行进度

    Args:
        report_id: 报告ID
        db: 数据库会话

    Returns:
        执行进度信息
    """
    try:
        execution_service = ExecutionService(db)
        progress = execution_service.get_execution_progress(report_id)

        if not progress:
            raise HTTPException(status_code=404, detail="报告不存在")

        return {
            "code": 0,
            "message": "success",
            "data": progress,
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取进度失败: {str(e)}")
