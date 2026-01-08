"""
API接口Schema定义
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime


class APIBase(BaseModel):
    """API基础Schema"""
    name: str = Field(..., description="接口名称", max_length=200)
    path: str = Field(..., description="接口路径", max_length=500)
    method: str = Field(..., description="HTTP方法", max_length=10)
    description: Optional[str] = Field(None, description="接口描述")
    folder_id: Optional[int] = Field(None, description="文件夹ID")


class APICreate(APIBase):
    """创建API Schema"""
    project_id: int = Field(..., description="项目ID")
    request_params: Optional[str] = Field("[]", description="请求参数(JSON)")
    request_headers: Optional[str] = Field("{}", description="请求头(JSON)")
    request_body: Optional[str] = Field(None, description="请求体(JSON)")
    response_example: Optional[str] = Field(None, description="响应示例(JSON)")
    tags: Optional[str] = Field(None, description="标签(JSON)")


class APIUpdate(BaseModel):
    """更新API Schema"""
    name: Optional[str] = Field(None, description="接口名称", max_length=200)
    path: Optional[str] = Field(None, description="接口路径", max_length=500)
    method: Optional[str] = Field(None, description="HTTP方法", max_length=10)
    description: Optional[str] = Field(None, description="接口描述")
    folder_id: Optional[int] = Field(None, description="文件夹ID")
    request_params: Optional[str] = Field(None, description="请求参数(JSON)")
    request_headers: Optional[str] = Field(None, description="请求头(JSON)")
    request_body: Optional[str] = Field(None, description="请求体(JSON)")
    response_example: Optional[str] = Field(None, description="响应示例(JSON)")
    tags: Optional[str] = Field(None, description="标签(JSON)")


class APIResponse(APIBase):
    """API响应Schema"""
    id: int
    project_id: int
    request_params: str
    request_headers: str
    request_body: Optional[str]
    response_example: Optional[str]
    tags: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class APITestRequest(BaseModel):
    """API测试请求Schema"""
    environment_id: int = Field(..., description="环境ID")
    variables: Optional[Dict[str, Any]] = Field(None, description="临时变量")


class APITestResponse(BaseModel):
    """API测试响应Schema"""
    success: bool
    status_code: int
    headers: Dict[str, str]
    body: Any
    response_time_ms: int
    error: Optional[str] = None
