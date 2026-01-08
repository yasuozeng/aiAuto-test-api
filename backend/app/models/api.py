"""
API接口模型
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.models import Base


class API(Base):
    """接口表"""
    __tablename__ = "apis"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, comment="接口ID")
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, comment="项目ID")
    folder_id = Column(Integer, comment="文件夹ID")
    name = Column(String(200), nullable=False, comment="接口名称")
    path = Column(String(500), nullable=False, comment="接口路径")
    method = Column(String(10), nullable=False, comment="HTTP方法")
    description = Column(Text, comment="接口描述")
    request_params = Column(Text, default="[]", comment="请求参数(JSON)")
    request_headers = Column(Text, default="{}", comment="请求头(JSON)")
    request_body = Column(Text, comment="请求体(JSON)")
    response_example = Column(Text, comment="响应示例(JSON)")
    tags = Column(Text, comment="标签(JSON)")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), comment="更新时间")
