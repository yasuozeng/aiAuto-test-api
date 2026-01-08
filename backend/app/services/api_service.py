"""
API接口服务
负责API接口的CRUD操作
"""
import json
from typing import List, Optional, Dict, Any, Tuple
from datetime import datetime
from sqlalchemy.orm import Session

from app.models import API, Project


class APIService:
    """API服务类"""

    def __init__(self, db: Session):
        """
        初始化服务

        Args:
            db: 数据库会话
        """
        self.db = db

    def create_api(
        self,
        project_id: int,
        name: str,
        path: str,
        method: str,
        description: Optional[str] = None,
        folder_id: Optional[int] = None,
        request_params: Optional[List[Dict[str, Any]]] = None,
        request_headers: Optional[Dict[str, str]] = None,
        request_body: Optional[Dict[str, Any]] = None,
        response_example: Optional[Dict[str, Any]] = None,
        tags: Optional[List[str]] = None,
    ) -> API:
        """
        创建API接口

        Args:
            project_id: 项目ID
            name: 接口名称
            path: 接口路径
            method: HTTP方法
            description: 接口描述
            folder_id: 文件夹ID
            request_params: 请求参数
            request_headers: 请求头
            request_body: 请求体
            response_example: 响应示例
            tags: 标签

        Returns:
            创建的API对象
        """
        api = API(
            project_id=project_id,
            folder_id=folder_id,
            name=name,
            path=path,
            method=method.upper(),
            description=description,
            request_params=json.dumps(request_params or [], ensure_ascii=False),
            request_headers=json.dumps(request_headers or {}, ensure_ascii=False),
            request_body=json.dumps(request_body, ensure_ascii=False) if request_body else None,
            response_example=json.dumps(response_example, ensure_ascii=False) if response_example else None,
            tags=json.dumps(tags or [], ensure_ascii=False),
        )

        self.db.add(api)
        self.db.commit()
        self.db.refresh(api)

        return api

    def update_api(
        self,
        api_id: int,
        name: Optional[str] = None,
        path: Optional[str] = None,
        method: Optional[str] = None,
        description: Optional[str] = None,
        folder_id: Optional[int] = None,
        request_params: Optional[List[Dict[str, Any]]] = None,
        request_headers: Optional[Dict[str, str]] = None,
        request_body: Optional[Dict[str, Any]] = None,
        response_example: Optional[Dict[str, Any]] = None,
        tags: Optional[List[str]] = None,
    ) -> Optional[API]:
        """
        更新API接口

        Args:
            api_id: API ID
            name: 接口名称
            path: 接口路径
            method: HTTP方法
            description: 接口描述
            folder_id: 文件夹ID
            request_params: 请求参数
            request_headers: 请求头
            request_body: 请求体
            response_example: 响应示例
            tags: 标签

        Returns:
            更新后的API对象
        """
        api = self.db.query(API).filter(API.id == api_id).first()
        if not api:
            return None

        if name is not None:
            api.name = name
        if path is not None:
            api.path = path
        if method is not None:
            api.method = method.upper()
        if description is not None:
            api.description = description
        if folder_id is not None:
            api.folder_id = folder_id
        if request_params is not None:
            api.request_params = json.dumps(request_params, ensure_ascii=False)
        if request_headers is not None:
            api.request_headers = json.dumps(request_headers, ensure_ascii=False)
        if request_body is not None:
            api.request_body = json.dumps(request_body, ensure_ascii=False)
        if response_example is not None:
            api.response_example = json.dumps(response_example, ensure_ascii=False)
        if tags is not None:
            api.tags = json.dumps(tags, ensure_ascii=False)

        api.updated_at = datetime.now()
        self.db.commit()
        self.db.refresh(api)

        return api

    def delete_api(self, api_id: int) -> bool:
        """
        删除API接口

        Args:
            api_id: API ID

        Returns:
            是否删除成功
        """
        api = self.db.query(API).filter(API.id == api_id).first()
        if not api:
            return False

        self.db.delete(api)
        self.db.commit()

        return True

    def get_api(self, api_id: int) -> Optional[API]:
        """
        获取API接口

        Args:
            api_id: API ID

        Returns:
            API对象
        """
        return self.db.query(API).filter(API.id == api_id).first()

    def list_apis(
        self,
        project_id: int,
        folder_id: Optional[int] = None,
        method: Optional[str] = None,
        keyword: Optional[str] = None,
        tags: Optional[List[str]] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> Tuple[List[API], int]:
        """
        获取API列表

        Args:
            project_id: 项目ID
            folder_id: 文件夹ID
            method: HTTP方法
            keyword: 关键词（搜索名称或路径）
            tags: 标签
            skip: 跳过条数
            limit: 返回条数

        Returns:
            (API列表, 总数)
        """
        query = self.db.query(API).filter(API.project_id == project_id)

        if folder_id is not None:
            query = query.filter(API.folder_id == folder_id)

        if method is not None:
            query = query.filter(API.method == method.upper())

        if keyword:
            query = query.filter(
                (API.name.contains(keyword)) | (API.path.contains(keyword))
            )

        # 标签搜索
        if tags:
            for tag in tags:
                query = query.filter(API.tags.contains(tag))

        # 按更新时间倒序
        query = query.order_by(API.updated_at.desc())

        total = query.count()
        apis = query.offset(skip).limit(limit).all()

        return apis, total

    def get_api_detail(self, api_id: int) -> Optional[Dict[str, Any]]:
        """
        获取API详情

        Args:
            api_id: API ID

        Returns:
            API详情字典
        """
        api = self.get_api(api_id)
        if not api:
            return None

        return {
            "id": api.id,
            "project_id": api.project_id,
            "folder_id": api.folder_id,
            "name": api.name,
            "path": api.path,
            "method": api.method,
            "description": api.description,
            "request_params": json.loads(api.request_params) if api.request_params else [],
            "request_headers": json.loads(api.request_headers) if api.request_headers else {},
            "request_body": json.loads(api.request_body) if api.request_body else None,
            "response_example": json.loads(api.response_example) if api.response_example else None,
            "tags": json.loads(api.tags) if api.tags else [],
            "created_at": api.created_at.isoformat() if api.created_at else None,
            "updated_at": api.updated_at.isoformat() if api.updated_at else None,
        }
