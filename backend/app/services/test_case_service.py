"""
测试用例服务
负责测试用例和步骤的CRUD操作
"""
import json
from typing import List, Optional, Dict, Any, Tuple
from datetime import datetime
from sqlalchemy.orm import Session

from app.models import TestCase, TestStep, API


class TestCaseService:
    """测试用例服务类"""

    def __init__(self, db: Session):
        """
        初始化服务

        Args:
            db: 数据库会话
        """
        self.db = db

    def create_test_case(
        self,
        project_id: int,
        name: str,
        description: Optional[str] = None,
        case_type: str = "normal",
        priority: str = "medium",
        status: str = "active",
        folder_id: Optional[int] = None,
        setup_hooks: Optional[List[Dict[str, Any]]] = None,
        teardown_hooks: Optional[List[Dict[str, Any]]] = None,
        created_by: Optional[int] = None,
    ) -> TestCase:
        """
        创建测试用例

        Args:
            project_id: 项目ID
            name: 用例名称
            description: 用例描述
            case_type: 用例类型
            priority: 优先级
            status: 状态
            folder_id: 文件夹ID
            setup_hooks: 前置钩子
            teardown_hooks: 后置钩子
            created_by: 创建人ID

        Returns:
            创建的测试用例对象
        """
        test_case = TestCase(
            project_id=project_id,
            folder_id=folder_id,
            name=name,
            description=description,
            case_type=case_type,
            priority=priority,
            status=status,
            setup_hooks=json.dumps(setup_hooks or [], ensure_ascii=False),
            teardown_hooks=json.dumps(teardown_hooks or [], ensure_ascii=False),
            created_by=created_by,
        )

        self.db.add(test_case)
        self.db.commit()
        self.db.refresh(test_case)

        return test_case

    def update_test_case(
        self,
        case_id: int,
        name: Optional[str] = None,
        description: Optional[str] = None,
        case_type: Optional[str] = None,
        priority: Optional[str] = None,
        status: Optional[str] = None,
        folder_id: Optional[int] = None,
        setup_hooks: Optional[List[Dict[str, Any]]] = None,
        teardown_hooks: Optional[List[Dict[str, Any]]] = None,
        updated_by: Optional[int] = None,
    ) -> Optional[TestCase]:
        """
        更新测试用例

        Args:
            case_id: 用例ID
            name: 用例名称
            description: 用例描述
            case_type: 用例类型
            priority: 优先级
            status: 状态
            folder_id: 文件夹ID
            setup_hooks: 前置钩子
            teardown_hooks: 后置钩子
            updated_by: 更新人ID

        Returns:
            更新后的测试用例对象
        """
        test_case = self.db.query(TestCase).filter(TestCase.id == case_id).first()
        if not test_case:
            return None

        if name is not None:
            test_case.name = name
        if description is not None:
            test_case.description = description
        if case_type is not None:
            test_case.case_type = case_type
        if priority is not None:
            test_case.priority = priority
        if status is not None:
            test_case.status = status
        if folder_id is not None:
            test_case.folder_id = folder_id
        if setup_hooks is not None:
            test_case.setup_hooks = json.dumps(setup_hooks, ensure_ascii=False)
        if teardown_hooks is not None:
            test_case.teardown_hooks = json.dumps(teardown_hooks, ensure_ascii=False)

        test_case.updated_by = updated_by
        test_case.updated_at = datetime.now()
        self.db.commit()
        self.db.refresh(test_case)

        return test_case

    def delete_test_case(self, case_id: int) -> bool:
        """
        删除测试用例

        Args:
            case_id: 用例ID

        Returns:
            是否删除成功
        """
        test_case = self.db.query(TestCase).filter(TestCase.id == case_id).first()
        if not test_case:
            return False

        self.db.delete(test_case)
        self.db.commit()

        return True

    def get_test_case(self, case_id: int) -> Optional[TestCase]:
        """
        获取测试用例

        Args:
            case_id: 用例ID

        Returns:
            测试用例对象
        """
        return self.db.query(TestCase).filter(TestCase.id == case_id).first()

    def list_test_cases(
        self,
        project_id: int,
        folder_id: Optional[int] = None,
        status: Optional[str] = None,
        priority: Optional[str] = None,
        case_type: Optional[str] = None,
        keyword: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> Tuple[List[TestCase], int]:
        """
        获取测试用例列表

        Args:
            project_id: 项目ID
            folder_id: 文件夹ID
            status: 状态
            priority: 优先级
            case_type: 用例类型
            keyword: 关键词
            skip: 跳过条数
            limit: 返回条数

        Returns:
            (用例列表, 总数)
        """
        query = self.db.query(TestCase).filter(TestCase.project_id == project_id)

        if folder_id is not None:
            query = query.filter(TestCase.folder_id == folder_id)

        if status is not None:
            query = query.filter(TestCase.status == status)

        if priority is not None:
            query = query.filter(TestCase.priority == priority)

        if case_type is not None:
            query = query.filter(TestCase.case_type == case_type)

        if keyword:
            query = query.filter(
                (TestCase.name.contains(keyword)) | (TestCase.description.contains(keyword))
            )

        # 按更新时间倒序
        query = query.order_by(TestCase.updated_at.desc())

        total = query.count()
        cases = query.offset(skip).limit(limit).all()

        return cases, total

    def get_case_detail(self, case_id: int) -> Optional[Dict[str, Any]]:
        """
        获取用例详情

        Args:
            case_id: 用例ID

        Returns:
            用例详情字典
        """
        case = self.get_test_case(case_id)
        if not case:
            return None

        # 获取用例的所有步骤
        steps = (
            self.db.query(TestStep)
            .filter(TestStep.case_id == case_id)
            .order_by(TestStep.step_order)
            .all()
        )

        step_list = []
        for step in steps:
            step_list.append({
                "id": step.id,
                "case_id": step.case_id,
                "api_id": step.api_id,
                "step_order": step.step_order,
                "name": step.name,
                "step_type": step.step_type,
                "request_config": json.loads(step.request_config) if step.request_config else {},
                "extractors": json.loads(step.extractors) if step.extractors else [],
                "validators": json.loads(step.validators) if step.validators else [],
                "skip": step.skip,
                "think_time": step.think_time,
                "created_at": step.created_at.isoformat() if step.created_at else None,
                "updated_at": step.updated_at.isoformat() if step.updated_at else None,
            })

        return {
            "id": case.id,
            "project_id": case.project_id,
            "folder_id": case.folder_id,
            "name": case.name,
            "description": case.description,
            "case_type": case.case_type,
            "priority": case.priority,
            "status": case.status,
            "setup_hooks": json.loads(case.setup_hooks) if case.setup_hooks else [],
            "teardown_hooks": json.loads(case.teardown_hooks) if case.teardown_hooks else [],
            "created_by": case.created_by,
            "updated_by": case.updated_by,
            "created_at": case.created_at.isoformat() if case.created_at else None,
            "updated_at": case.updated_at.isoformat() if case.updated_at else None,
            "steps": step_list,
        }

    def copy_test_case(
        self,
        case_id: int,
        new_name: str,
        target_project_id: Optional[int] = None,
    ) -> Optional[TestCase]:
        """
        复制测试用例

        Args:
            case_id: 源用例ID
            new_name: 新用例名称
            target_project_id: 目标项目ID（默认为同一项目）

        Returns:
            新创建的测试用例对象
        """
        source_case = self.get_test_case(case_id)
        if not source_case:
            return None

        project_id = target_project_id or source_case.project_id

        # 创建新用例
        new_case = TestCase(
            project_id=project_id,
            folder_id=source_case.folder_id,
            name=new_name,
            description=source_case.description,
            case_type=source_case.case_type,
            priority=source_case.priority,
            status=source_case.status,
            setup_hooks=source_case.setup_hooks,
            teardown_hooks=source_case.teardown_hooks,
            created_by=source_case.created_by,
        )

        self.db.add(new_case)
        self.db.flush()

        # 复制所有步骤
        source_steps = (
            self.db.query(TestStep)
            .filter(TestStep.case_id == case_id)
            .order_by(TestStep.step_order)
            .all()
        )

        for source_step in source_steps:
            new_step = TestStep(
                case_id=new_case.id,
                api_id=source_step.api_id,
                step_order=source_step.step_order,
                name=source_step.name,
                step_type=source_step.step_type,
                request_config=source_step.request_config,
                extractors=source_step.extractors,
                validators=source_step.validators,
                skip=source_step.skip,
                think_time=source_step.think_time,
            )
            self.db.add(new_step)

        self.db.commit()
        self.db.refresh(new_case)

        return new_case

    # ========== 步骤相关方法 ==========

    def add_step(
        self,
        case_id: int,
        name: str,
        step_order: int,
        api_id: Optional[int] = None,
        step_type: str = "api",
        request_config: Optional[Dict[str, Any]] = None,
        extractors: Optional[List[Dict[str, Any]]] = None,
        validators: Optional[List[Dict[str, Any]]] = None,
        skip: bool = False,
        think_time: int = 0,
    ) -> TestStep:
        """
        添加测试步骤

        Args:
            case_id: 用例ID
            name: 步骤名称
            step_order: 步骤顺序
            api_id: 关联API ID
            step_type: 步骤类型
            request_config: 请求配置
            extractors: 提取器列表
            validators: 断言列表
            skip: 是否跳过
            think_time: 思考时间（毫秒）

        Returns:
            创建的测试步骤对象
        """
        step = TestStep(
            case_id=case_id,
            api_id=api_id,
            step_order=step_order,
            name=name,
            step_type=step_type,
            request_config=json.dumps(request_config or {}, ensure_ascii=False),
            extractors=json.dumps(extractors or [], ensure_ascii=False),
            validators=json.dumps(validators or [], ensure_ascii=False),
            skip=skip,
            think_time=think_time,
        )

        self.db.add(step)
        self.db.commit()
        self.db.refresh(step)

        return step

    def update_step(
        self,
        step_id: int,
        name: Optional[str] = None,
        step_order: Optional[int] = None,
        api_id: Optional[int] = None,
        step_type: Optional[str] = None,
        request_config: Optional[Dict[str, Any]] = None,
        extractors: Optional[List[Dict[str, Any]]] = None,
        validators: Optional[List[Dict[str, Any]]] = None,
        skip: Optional[bool] = None,
        think_time: Optional[int] = None,
    ) -> Optional[TestStep]:
        """
        更新测试步骤

        Args:
            step_id: 步骤ID
            name: 步骤名称
            step_order: 步骤顺序
            api_id: 关联API ID
            step_type: 步骤类型
            request_config: 请求配置
            extractors: 提取器列表
            validators: 断言列表
            skip: 是否跳过
            think_time: 思考时间

        Returns:
            更新后的测试步骤对象
        """
        step = self.db.query(TestStep).filter(TestStep.id == step_id).first()
        if not step:
            return None

        if name is not None:
            step.name = name
        if step_order is not None:
            step.step_order = step_order
        if api_id is not None:
            step.api_id = api_id
        if step_type is not None:
            step.step_type = step_type
        if request_config is not None:
            step.request_config = json.dumps(request_config, ensure_ascii=False)
        if extractors is not None:
            step.extractors = json.dumps(extractors, ensure_ascii=False)
        if validators is not None:
            step.validators = json.dumps(validators, ensure_ascii=False)
        if skip is not None:
            step.skip = skip
        if think_time is not None:
            step.think_time = think_time

        step.updated_at = datetime.now()
        self.db.commit()
        self.db.refresh(step)

        return step

    def delete_step(self, step_id: int) -> bool:
        """
        删除测试步骤

        Args:
            step_id: 步骤ID

        Returns:
            是否删除成功
        """
        step = self.db.query(TestStep).filter(TestStep.id == step_id).first()
        if not step:
            return False

        self.db.delete(step)
        self.db.commit()

        return True

    def get_case_steps(self, case_id: int) -> List[TestStep]:
        """
        获取用例的所有步骤

        Args:
            case_id: 用例ID

        Returns:
            步骤列表
        """
        return (
            self.db.query(TestStep)
            .filter(TestStep.case_id == case_id)
            .order_by(TestStep.step_order)
            .all()
        )
