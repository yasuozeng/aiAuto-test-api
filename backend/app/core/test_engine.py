"""
测试执行引擎
负责执行测试用例和测试步骤
"""
import json
import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime
from sqlalchemy.orm import Session

from app.models import TestCase, TestStep, API, Environment
from app.utils.http_client import HttpClient
from app.utils.variable_renderer import VariableRenderer
from app.utils.assertions import AssertionValidator
from app.utils.extractors import VariableExtractor


class ExecutionContext:
    """执行上下文类"""

    def __init__(self, environment: Optional[Environment] = None):
        """
        初始化执行上下文

        Args:
            environment: 环境配置
        """
        self.variables: Dict[str, Any] = {}
        self.history: List[Dict[str, Any]] = []
        self.current_case_id: Optional[int] = None
        self.current_step_id: Optional[int] = None

        # 加载环境变量
        if environment:
            try:
                env_vars = json.loads(environment.variables) if environment.variables else {}
                self.variables.update(env_vars)
            except json.JSONDecodeError:
                pass

    def set_variable(self, name: str, value: Any):
        """设置变量"""
        self.variables[name] = value

    def get_variable(self, name: str, default: Any = None) -> Any:
        """获取变量"""
        keys = name.split(".")
        value = self.variables
        for key in keys:
            if isinstance(value, dict):
                value = value.get(key)
            else:
                return default
        return value if value is not None else default

    def add_history(self, record: Dict[str, Any]):
        """添加历史记录"""
        self.history.append(record)

    def clear(self):
        """清空上下文"""
        self.variables = {}
        self.history = []
        self.current_case_id = None
        self.current_step_id = None


class TestResult:
    """测试结果类"""

    def __init__(self):
        """初始化测试结果"""
        self.case_id: Optional[int] = None
        self.case_name: str = ""
        self.status: str = "pending"  # pending, running, passed, failed, skipped
        self.total_steps: int = 0
        self.passed_steps: int = 0
        self.failed_steps: int = 0
        self.skipped_steps: int = 0
        self.duration_ms: int = 0
        self.error_message: Optional[str] = None
        self.step_results: List[Dict[str, Any]] = []
        self.start_time: Optional[datetime] = None
        self.end_time: Optional[datetime] = None

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "case_id": self.case_id,
            "case_name": self.case_name,
            "status": self.status,
            "total_steps": self.total_steps,
            "passed_steps": self.passed_steps,
            "failed_steps": self.failed_steps,
            "skipped_steps": self.skipped_steps,
            "duration_ms": self.duration_ms,
            "error_message": self.error_message,
            "step_results": self.step_results,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
        }


class TestEngine:
    """测试执行引擎"""

    def __init__(self, db: Session):
        """
        初始化测试引擎

        Args:
            db: 数据库会话
        """
        self.db = db
        self.http_client = HttpClient()
        self.variable_renderer = VariableRenderer()
        self.assertion_validator = AssertionValidator()
        self.variable_extractor = VariableExtractor()

    async def execute_case(
        self,
        case_id: int,
        environment_id: int,
        context: Optional[ExecutionContext] = None,
    ) -> TestResult:
        """
        执行单个测试用例

        Args:
            case_id: 用例ID
            environment_id: 环境ID
            context: 执行上下文（可选）

        Returns:
            测试结果
        """
        result = TestResult()
        result.case_id = case_id
        result.start_time = datetime.now()

        # 初始化上下文
        if context is None:
            environment = self.db.query(Environment).filter(Environment.id == environment_id).first()
            context = ExecutionContext(environment)
        context.current_case_id = case_id

        try:
            # 查询测试用例
            case = self.db.query(TestCase).filter(TestCase.id == case_id).first()
            if not case:
                raise ValueError(f"测试用例不存在: {case_id}")

            result.case_name = case.name
            result.status = "running"

            # 获取用例的所有步骤（按顺序）
            steps = (
                self.db.query(TestStep)
                .filter(TestStep.case_id == case_id)
                .order_by(TestStep.step_order)
                .all()
            )

            result.total_steps = len(steps)

            # 执行每个步骤
            for step in steps:
                context.current_step_id = step.id
                step_result = await self.execute_step(step, environment_id, context)
                result.step_results.append(step_result)

                # 更新统计
                if step_result["status"] == "passed":
                    result.passed_steps += 1
                elif step_result["status"] == "failed":
                    result.failed_steps += 1
                elif step_result["status"] == "skipped":
                    result.skipped_steps += 1

                # 如果步骤失败且未配置继续执行，则中断
                if step_result["status"] == "failed" and not self._should_continue_on_failure():
                    result.status = "failed"
                    result.error_message = f"步骤失败: {step.name}"
                    break

            # 所有步骤执行完成，判断最终状态
            if result.status == "running":
                if result.failed_steps > 0:
                    result.status = "failed"
                else:
                    result.status = "passed"

        except Exception as e:
            result.status = "failed"
            result.error_message = str(e)

        finally:
            result.end_time = datetime.now()
            if result.start_time:
                result.duration_ms = int((result.end_time - result.start_time).total_seconds() * 1000)

        return result

    async def execute_step(
        self,
        step: TestStep,
        environment_id: int,
        context: ExecutionContext,
    ) -> Dict[str, Any]:
        """
        执行单个测试步骤

        Args:
            step: 测试步骤对象
            environment_id: 环境ID
            context: 执行上下文

        Returns:
            步骤执行结果
        """
        step_result = {
            "step_id": step.id,
            "step_name": step.name,
            "step_order": step.step_order,
            "status": "pending",
            "request": {},
            "response": None,
            "extracted_variables": {},
            "validation_results": [],
            "error": None,
            "response_time_ms": 0,
        }

        start_time = datetime.now()

        try:
            # 检查是否跳过
            if step.skip:
                step_result["status"] = "skipped"
                return step_result

            step_result["status"] = "running"

            # 解析请求配置
            request_config = json.loads(step.request_config) if step.request_config else {}
            api_id = step.api_id

            # 获取关联的API信息
            api = None
            if api_id:
                api = self.db.query(API).filter(API.id == api_id).first()

            # 获取环境信息
            environment = self.db.query(Environment).filter(Environment.id == environment_id).first()

            # 构建请求
            request = self._build_request(request_config, api, environment, context)
            step_result["request"] = request

            # 发送HTTP请求
            response = await self.http_client.async_request(
                method=request["method"],
                url=request["url"],
                headers=request["headers"],
                params=request.get("params"),
                json=request.get("json"),
                data=request.get("data"),
            )

            step_result["response"] = response
            step_result["response_time_ms"] = response.get("response_time_ms", 0)

            # 检查HTTP请求是否成功
            if not response.get("success"):
                step_result["status"] = "failed"
                step_result["error"] = response.get("error", "HTTP请求失败")
                return step_result

            # 提取变量
            extractors = json.loads(step.extractors) if step.extractors else []
            if extractors:
                extracted_vars = self.variable_extractor.extract(response, extractors)
                step_result["extracted_variables"] = extracted_vars
                # 将提取的变量添加到上下文
                context.variables.update(extracted_vars)

            # 验证断言
            validators = json.loads(step.validators) if step.validators else []
            if validators:
                validation_results = self.assertion_validator.validate(response, validators)
                step_result["validation_results"] = validation_results

                # 检查是否有断言失败
                failed_assertions = [v for v in validation_results if not v.get("passed", False)]
                if failed_assertions:
                    step_result["status"] = "failed"
                    step_result["error"] = f"断言失败: {failed_assertions[0].get('error', '未知错误')}"
                    return step_result

            step_result["status"] = "passed"

        except Exception as e:
            step_result["status"] = "failed"
            step_result["error"] = str(e)

        finally:
            end_time = datetime.now()
            if start_time:
                step_result["response_time_ms"] = int((end_time - start_time).total_seconds() * 1000)

        return step_result

    def _build_request(
        self,
        request_config: Dict[str, Any],
        api: Optional[API],
        environment: Optional[Environment],
        context: ExecutionContext,
    ) -> Dict[str, Any]:
        """
        构建HTTP请求

        Args:
            request_config: 请求配置
            api: API对象
            environment: 环境对象
            context: 执行上下文

        Returns:
            构建好的请求字典
        """
        # 合并API配置和请求配置
        if api:
            # 从API获取默认配置
            api_request_params = json.loads(api.request_params) if api.request_params else []
            api_request_headers = json.loads(api.request_headers) if api.request_headers else {}
            api_request_body = json.loads(api.request_body) if api.request_body else None

            # 解析API的请求参数
            params = {}
            for param in api_request_params:
                name = param.get("name")
                value = param.get("value", "")
                if name:
                    params[name] = value

            request = {
                "method": api.method,
                "path": api.path,
                "headers": api_request_headers,
                "params": params,
                "json": api_request_body,
            }
        else:
            request = {
                "method": request_config.get("method", "GET"),
                "path": request_config.get("path", "/"),
                "headers": request_config.get("headers", {}),
                "params": request_config.get("params", {}),
                "json": request_config.get("body"),
                "data": request_config.get("data"),
            }

        # 合并请求配置
        if "method" in request_config:
            request["method"] = request_config["method"]
        if "path" in request_config:
            request["path"] = request_config["path"]
        if "headers" in request_config:
            request["headers"].update(request_config.get("headers", {}))
        if "params" in request_config:
            request["params"].update(request_config.get("params", {}))
        if "body" in request_config:
            request["json"] = request_config.get("body")

        # 渲染变量
        request = self.variable_renderer.render(request, context.variables)

        # 添加环境配置
        if environment:
            # 添加全局请求头
            env_headers = json.loads(environment.headers) if environment.headers else {}
            request["headers"].update(env_headers)

            # 构建完整URL
            base_url = environment.base_url
            path = request.get("path", "/")
            request["url"] = self.http_client.build_url(base_url, path, request.get("path_params"))
        else:
            request["url"] = request.get("path", "/")

        return request

    def _should_continue_on_failure(self) -> bool:
        """
        是否在失败时继续执行
        可以从配置或上下文中读取

        Returns:
            是否继续
        """
        # TODO: 从配置中读取
        return False

    async def execute_batch(
        self,
        case_ids: List[int],
        environment_id: int,
        concurrent: bool = False,
    ) -> List[TestResult]:
        """
        批量执行测试用例

        Args:
            case_ids: 用例ID列表
            environment_id: 环境ID
            concurrent: 是否并发执行

        Returns:
            测试结果列表
        """
        results = []

        if concurrent:
            # 并发执行
            tasks = [
                self.execute_case(case_id, environment_id)
                for case_id in case_ids
            ]
            results = await asyncio.gather(*tasks)
        else:
            # 顺序执行
            context = ExecutionContext()
            for case_id in case_ids:
                result = await self.execute_case(case_id, environment_id, context)
                results.append(result)

                # 如果用例失败，可以选择中断或继续
                if result.status == "failed" and not self._should_continue_on_failure():
                    break

        return results

    def close(self):
        """关闭资源"""
        if self.http_client:
            self.http_client.close()
