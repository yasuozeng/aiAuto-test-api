"""
定时任务Schema定义
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class ScheduleBase(BaseModel):
    """定时任务基础Schema"""
    name: str = Field(..., description="任务名称", max_length=200)
    project_id: int = Field(..., description="项目ID")
    cron_expression: str = Field(..., description="Cron表达式", max_length=100)


class ScheduleCreate(ScheduleBase):
    """创建定时任务Schema"""
    case_ids: List[int] = Field(..., description="用例ID列表")
    environment_id: Optional[int] = Field(None, description="执行环境ID")
    notification_config: Optional[Dict[str, Any]] = Field(None, description="通知配置")


class ScheduleUpdate(BaseModel):
    """更新定时任务Schema"""
    name: Optional[str] = Field(None, description="任务名称", max_length=200)
    cron_expression: Optional[str] = Field(None, description="Cron表达式", max_length=100)
    case_ids: Optional[List[int]] = Field(None, description="用例ID列表")
    environment_id: Optional[int] = Field(None, description="执行环境ID")
    notification_config: Optional[Dict[str, Any]] = Field(None, description="通知配置")


class ScheduleResponse(ScheduleBase):
    """定时任务响应Schema"""
    id: int
    case_ids: str
    environment_id: Optional[int]
    is_enabled: bool
    next_run_time: Optional[datetime]
    last_run_time: Optional[datetime]
    notification_config: str
    created_by: Optional[int]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ScheduleDetailResponse(ScheduleResponse):
    """定时任务详情Schema"""
    cases: List[Dict[str, Any]] = Field(default_factory=list)
    execution_history: List[Dict[str, Any]] = Field(default_factory=list)


class ScheduleToggleRequest(BaseModel):
    """启用/禁用定时任务Schema"""
    enabled: bool = Field(..., description="是否启用")


class ScheduleExecutionHistory(BaseModel):
    """定时任务执行历史Schema"""
    report_id: int
    report_name: str
    status: str
    execution_time: datetime
    duration_ms: int
    passed_cases: int
    failed_cases: int


class CronValidationRequest(BaseModel):
    """Cron表达式验证请求Schema"""
    cron_expression: str = Field(..., description="Cron表达式")


class CronValidationResponse(BaseModel):
    """Cron表达式验证响应Schema"""
    valid: bool
    error: Optional[str] = None
    next_run_times: List[datetime] = Field(default_factory=list)
