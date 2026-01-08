"""
测试用例Schema定义
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class TestCaseBase(BaseModel):
    """测试用例基础Schema"""
    name: str = Field(..., description="用例名称", max_length=200)
    description: Optional[str] = Field(None, description="用例描述")
    case_type: Optional[str] = Field("normal", description="用例类型")
    priority: Optional[str] = Field("medium", description="优先级")
    status: Optional[str] = Field("active", description="状态")
    folder_id: Optional[int] = Field(None, description="文件夹ID")


class TestCaseCreate(TestCaseBase):
    """创建测试用例Schema"""
    project_id: int = Field(..., description="项目ID")
    setup_hooks: Optional[str] = Field("[]", description="前置钩子(JSON)")
    teardown_hooks: Optional[str] = Field("[]", description="后置钩子(JSON)")


class TestCaseUpdate(BaseModel):
    """更新测试用例Schema"""
    name: Optional[str] = Field(None, description="用例名称", max_length=200)
    description: Optional[str] = Field(None, description="用例描述")
    case_type: Optional[str] = Field(None, description="用例类型")
    priority: Optional[str] = Field(None, description="优先级")
    status: Optional[str] = Field(None, description="状态")
    folder_id: Optional[int] = Field(None, description="文件夹ID")
    setup_hooks: Optional[str] = Field(None, description="前置钩子(JSON)")
    teardown_hooks: Optional[str] = Field(None, description="后置钩子(JSON)")


class TestCaseResponse(TestCaseBase):
    """测试用例响应Schema"""
    id: int
    project_id: int
    setup_hooks: str
    teardown_hooks: str
    created_by: Optional[int]
    updated_by: Optional[int]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TestStepBase(BaseModel):
    """测试步骤基础Schema"""
    name: str = Field(..., description="步骤名称", max_length=200)
    step_order: int = Field(..., description="步骤顺序")
    step_type: Optional[str] = Field("api", description="步骤类型")


class TestStepCreate(TestStepBase):
    """创建测试步骤Schema"""
    api_id: Optional[int] = Field(None, description="关联接口ID")
    request_config: str = Field(..., description="请求配置(JSON)")
    extractors: Optional[str] = Field("[]", description="提取器(JSON)")
    validators: Optional[str] = Field("[]", description="断言验证器(JSON)")
    skip: Optional[bool] = Field(False, description="是否跳过")
    think_time: Optional[int] = Field(0, description="思考时间(毫秒)")


class TestStepUpdate(BaseModel):
    """更新测试步骤Schema"""
    name: Optional[str] = Field(None, description="步骤名称", max_length=200)
    step_order: Optional[int] = Field(None, description="步骤顺序")
    step_type: Optional[str] = Field(None, description="步骤类型")
    api_id: Optional[int] = Field(None, description="关联接口ID")
    request_config: Optional[str] = Field(None, description="请求配置(JSON)")
    extractors: Optional[str] = Field(None, description="提取器(JSON)")
    validators: Optional[str] = Field(None, description="断言验证器(JSON)")
    skip: Optional[bool] = Field(None, description="是否跳过")
    think_time: Optional[int] = Field(None, description="思考时间(毫秒)")


class TestStepResponse(TestStepBase):
    """测试步骤响应Schema"""
    id: int
    case_id: int
    api_id: Optional[int]
    request_config: str
    extractors: str
    validators: str
    skip: bool
    think_time: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TestCaseDetailResponse(TestCaseResponse):
    """测试用例详情响应Schema"""
    steps: List[TestStepResponse] = []


class TestCaseCopyRequest(BaseModel):
    """复制用例请求Schema"""
    new_name: str = Field(..., description="新用例名称")
    target_project_id: Optional[int] = Field(None, description="目标项目ID")
