"""
测试用例模型
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.models import Base


class TestCase(Base):
    """测试用例表"""
    __tablename__ = "test_cases"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, comment="用例ID")
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, comment="项目ID")
    folder_id = Column(Integer, comment="文件夹ID")
    name = Column(String(200), nullable=False, comment="用例名称")
    description = Column(Text, comment="用例描述")
    case_type = Column(String(20), default="normal", comment="用例类型")
    priority = Column(String(20), default="medium", comment="优先级")
    status = Column(String(20), default="active", comment="状态")
    setup_hooks = Column(Text, default="[]", comment="前置钩子(JSON)")
    teardown_hooks = Column(Text, default="[]", comment="后置钩子(JSON)")
    created_by = Column(Integer, ForeignKey("users.id"), comment="创建人")
    updated_by = Column(Integer, ForeignKey("users.id"), comment="更新人")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), comment="更新时间")


class TestStep(Base):
    """测试步骤表"""
    __tablename__ = "test_steps"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, comment="步骤ID")
    case_id = Column(Integer, ForeignKey("test_cases.id", ondelete="CASCADE"), nullable=False, comment="用例ID")
    api_id = Column(Integer, ForeignKey("apis.id", ondelete="SET NULL"), comment="关联接口ID")
    step_order = Column(Integer, nullable=False, comment="步骤顺序")
    name = Column(String(200), nullable=False, comment="步骤名称")
    step_type = Column(String(20), default="api", comment="步骤类型")
    request_config = Column(Text, nullable=False, comment="请求配置(JSON)")
    extractors = Column(Text, default="[]", comment="提取器(JSON)")
    validators = Column(Text, default="[]", comment="断言验证器(JSON)")
    skip = Column(Boolean, default=False, comment="是否跳过")
    think_time = Column(Integer, default=0, comment="思考时间(毫秒)")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), comment="更新时间")


class TestReport(Base):
    """测试报告表"""
    __tablename__ = "test_reports"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, comment="报告ID")
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, comment="项目ID")
    schedule_id = Column(Integer, ForeignKey("schedules.id", ondelete="SET NULL"), comment="定时任务ID")
    environment_id = Column(Integer, ForeignKey("environments.id"), comment="环境ID")
    name = Column(String(200), nullable=False, comment="报告名称")
    execution_type = Column(String(20), default="manual", comment="执行类型")
    status = Column(String(20), default="running", comment="报告状态")
    total_cases = Column(Integer, default=0, comment="总用例数")
    passed_cases = Column(Integer, default=0, comment="通过用例数")
    failed_cases = Column(Integer, default=0, comment="失败用例数")
    skipped_cases = Column(Integer, default=0, comment="跳过用例数")
    total_steps = Column(Integer, default=0, comment="总步骤数")
    passed_steps = Column(Integer, default=0, comment="通过步骤数")
    failed_steps = Column(Integer, default=0, comment="失败步骤数")
    duration_ms = Column(Integer, default=0, comment="总耗时(毫秒)")
    error_message = Column(Text, comment="错误信息")
    statistics = Column(Text, default="{}", comment="统计信息(JSON)")
    created_by = Column(Integer, ForeignKey("users.id"), comment="执行人")
    started_at = Column(DateTime(timezone=True), server_default=func.now(), comment="开始时间")
    finished_at = Column(DateTime(timezone=True), comment="完成时间")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")


class Schedule(Base):
    """定时任务表"""
    __tablename__ = "schedules"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, comment="任务ID")
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, comment="项目ID")
    name = Column(String(200), nullable=False, comment="任务名称")
    case_ids = Column(Text, nullable=False, comment="用例ID列表(JSON)")
    cron_expression = Column(String(100), nullable=False, comment="Cron表达式")
    environment_id = Column(Integer, ForeignKey("environments.id"), comment="执行环境ID")
    is_enabled = Column(Boolean, default=True, comment="是否启用")
    next_run_time = Column(DateTime(timezone=True), comment="下次执行时间")
    last_run_time = Column(DateTime(timezone=True), comment="上次执行时间")
    notification_config = Column(Text, default="{}", comment="通知配置(JSON)")
    created_by = Column(Integer, ForeignKey("users.id"), comment="创建人")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), comment="更新时间")
