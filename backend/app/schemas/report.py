"""
测试报告Schema定义
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class TestReportBase(BaseModel):
    """测试报告基础Schema"""
    name: str = Field(..., description="报告名称", max_length=200)
    project_id: int = Field(..., description="项目ID")
    environment_id: Optional[int] = Field(None, description="环境ID")


class TestReportResponse(BaseModel):
    """测试报告响应Schema"""
    id: int
    project_id: int
    schedule_id: Optional[int]
    environment_id: Optional[int]
    name: str
    execution_type: str
    status: str
    total_cases: int
    passed_cases: int
    failed_cases: int
    skipped_cases: int
    total_steps: int
    passed_steps: int
    failed_steps: int
    duration_ms: int
    error_message: Optional[str]
    statistics: str
    created_by: Optional[int]
    started_at: datetime
    finished_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


class TestReportDetail(TestReportResponse):
    """测试报告详情Schema"""
    results: List[Dict[str, Any]] = Field(default_factory=list)


class TestCaseResult(BaseModel):
    """用例执行结果Schema"""
    case_id: int
    case_name: str
    status: str
    total_steps: int
    passed_steps: int
    failed_steps: int
    duration_ms: int
    error: Optional[str] = None
    steps: List[Dict[str, Any]] = Field(default_factory=list)


class ReportStatistics(BaseModel):
    """报告统计Schema"""
    total_cases: int
    passed_cases: int
    failed_cases: int
    skipped_cases: int
    pass_rate: float
    total_steps: int
    passed_steps: int
    failed_steps: int
    step_pass_rate: float
    total_duration_ms: int
    avg_duration_ms: float
    min_duration_ms: int
    max_duration_ms: int


class ReportListResponse(BaseModel):
    """报告列表响应Schema"""
    items: List[TestReportResponse]
    total: int
    page: int
    page_size: int


class ReportExportRequest(BaseModel):
    """报告导出请求Schema"""
    format: str = Field(..., description="导出格式: html, pdf, json")
    include_details: bool = Field(True, description="是否包含详情")
    include_statistics: bool = Field(True, description="是否包含统计")
