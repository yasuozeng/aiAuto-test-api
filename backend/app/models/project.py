"""
项目模型
"""
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, ARRAY
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.models import Base


class Project(Base):
    """项目表"""
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, comment="项目ID")
    name = Column(String(200), nullable=False, comment="项目名称")
    description = Column(Text, comment="项目描述")
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), comment="负责人ID")
    is_public = Column(Boolean, default=False, comment="是否公开")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), comment="更新时间")

    # 关系
    owner = relationship("User", foreign_keys=[owner_id])


class Environment(Base):
    """环境配置表"""
    __tablename__ = "environments"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, comment="环境ID")
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, comment="项目ID")
    name = Column(String(50), nullable=False, comment="环境名称")
    base_url = Column(String(500), nullable=False, comment="基础URL")
    variables = Column(Text, default="{}", comment="环境变量(JSON)")
    headers = Column(Text, default="{}", comment="全局请求头(JSON)")
    is_default = Column(Boolean, default=False, comment="是否默认环境")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), comment="更新时间")
