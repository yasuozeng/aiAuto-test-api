"""
测试执行Schema定义
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class ExecuteRequest(BaseModel):
    """执行测试请求Schema"""
    case_ids: List[int] = Field(..., description="用例ID列表")
    environment_id: int = Field(..., description="环境ID")
    execution_name: Optional[str] = Field(None, description="执行名称")
    config: Optional[Dict[str, Any]] = Field(None, description="执行配置")


class BatchExecuteRequest(BaseModel):
    """批量执行测试请求Schema"""
    project_id: int = Field(..., description="项目ID")
    environment_id: int = Field(..., description="环境ID")
    execution_name: Optional[str] = Field(None, description="执行名称")
    config: Optional[Dict[str, Any]] = Field(
        default_factory=lambda: {
            "concurrency": 1,
            "timeout": 30000,
            "stop_on_failure": False
        },
        description="执行配置"
    )


class ExecuteResponse(BaseModel):
    """执行测试响应Schema"""
    report_id: int
    status: str
    message: str


class ExecutionProgress(BaseModel):
    """执行进度Schema"""
    report_id: int
    status: str
    total_cases: int
    completed_cases: int
    total_steps: int
    completed_steps: int
    passed_steps: int
    failed_steps: int
    current_step: Optional[str] = None
    start_time: datetime
    estimated_end_time: Optional[datetime] = None


class StepExecutionResult(BaseModel):
    """步骤执行结果Schema"""
    step_id: int
    step_name: str
    status: str
    request: Dict[str, Any]
    response: Optional[Dict[str, Any]] = None
    response_time_ms: int
    error: Optional[str] = None
    extracted_variables: Dict[str, Any] = Field(default_factory=dict)
    validation_results: List[Dict[str, Any]] = Field(default_factory=list)


class WebSocketMessage(BaseModel):
    """WebSocket消息Schema"""
    type: str = Field(..., description="消息类型: progress, step_result, completion, error")
    data: Dict[str, Any] = Field(..., description="消息数据")
    timestamp: datetime = Field(default_factory=datetime.now)


class ProgressUpdate(BaseModel):
    """进度更新消息"""
    type: str = "progress"
    report_id: int
    total_cases: int
    completed_cases: int
    total_steps: int
    completed_steps: int
    passed_steps: int
    failed_steps: int
    current_step: Optional[str] = None


class StepResultUpdate(BaseModel):
    """步骤结果消息"""
    type: str = "step_result"
    report_id: int
    case_id: int
    step_id: int
    result: StepExecutionResult


class CompletionUpdate(BaseModel):
    """完成消息"""
    type: str = "completion"
    report_id: int
    status: str
    total_cases: int
    passed_cases: int
    failed_cases: int
    duration_ms: int
