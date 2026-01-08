"""
测试执行服务
负责创建和管理测试执行任务
"""
import json
from typing import List, Dict, Any, Optional
from datetime import datetime
from sqlalchemy.orm import Session

from app.models import TestCase, TestReport, Environment, Schedule, TestStep
from app.core.test_engine import TestEngine, ExecutionContext
from app.core.websocket import manager


class ExecutionService:
    """测试执行服务类"""

    def __init__(self, db: Session):
        """
        初始化执行服务

        Args:
            db: 数据库会话
        """
        self.db = db
        self.test_engine = TestEngine(db)

    async def execute_test_cases(
        self,
        case_ids: List[int],
        environment_id: int,
        execution_name: Optional[str] = None,
        execution_type: str = "manual",
        schedule_id: Optional[int] = None,
        created_by: Optional[int] = None,
    ) -> TestReport:
        """
        执行测试用例

        Args:
            case_ids: 用例ID列表
            environment_id: 环境ID
            execution_name: 执行名称
            execution_type: 执行类型（manual/scheduled）
            schedule_id: 定时任务ID
            created_by: 执行人ID

        Returns:
            测试报告
        """
        # 获取环境信息
        environment = self.db.query(Environment).filter(Environment.id == environment_id).first()
        if not environment:
            raise ValueError(f"环境不存在: {environment_id}")

        # 获取项目ID
        if case_ids:
            first_case = self.db.query(TestCase).filter(TestCase.id == case_ids[0]).first()
            project_id = first_case.project_id if first_case else None
        else:
            project_id = None

        # 创建测试报告
        report = TestReport(
            project_id=project_id,
            schedule_id=schedule_id,
            environment_id=environment_id,
            name=execution_name or f"测试执行_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            execution_type=execution_type,
            status="running",
            total_cases=len(case_ids),
            created_by=created_by,
            started_at=datetime.now(),
        )

        self.db.add(report)
        self.db.commit()
        self.db.refresh(report)

        # 发送执行开始通知
        await manager.send_progress(
            report_id=report.id,
            total_cases=len(case_ids),
            completed_cases=0,
            total_steps=0,
            completed_steps=0,
            passed_steps=0,
            failed_steps=0,
        )

        try:
            # 初始化统计
            total_steps = 0
            completed_steps = 0
            passed_steps = 0
            failed_steps = 0
            passed_cases = 0
            failed_cases = 0

            # 共享执行上下文（用于变量传递）
            context = ExecutionContext(environment)

            # 逐个执行用例
            for i, case_id in enumerate(case_ids):
                try:
                    # 执行用例
                    case_result = await self.test_engine.execute_case(
                        case_id=case_id,
                        environment_id=environment_id,
                        context=context,
                    )

                    # 更新统计
                    total_steps += case_result.total_steps
                    completed_steps += case_result.total_steps
                    passed_steps += case_result.passed_steps
                    failed_steps += case_result.failed_steps

                    if case_result.status == "passed":
                        passed_cases += 1
                    elif case_result.status == "failed":
                        failed_cases += 1

                    # 保存步骤结果到statistics字段
                    self._save_case_results(report.id, case_id, case_result)

                    # 发送用例完成通知
                    await manager.send_case_result(report.id, case_result.to_dict())

                    # 发送进度更新
                    await manager.send_progress(
                        report_id=report.id,
                        total_cases=len(case_ids),
                        completed_cases=i + 1,
                        total_steps=total_steps,
                        completed_steps=completed_steps,
                        passed_steps=passed_steps,
                        failed_steps=failed_steps,
                    )

                except Exception as e:
                    # 用例执行失败
                    failed_cases += 1
                    await manager.send_error(
                        report_id=report.id,
                        error_message=f"用例执行异常: {str(e)}",
                    )

            # 计算总耗时
            finished_at = datetime.now()
            duration_ms = int((finished_at - report.started_at).total_seconds() * 1000) if report.started_at else 0

            # 更新报告状态
            report.status = "passed" if failed_cases == 0 else "failed"
            report.total_steps = total_steps
            report.passed_steps = passed_steps
            report.failed_steps = failed_steps
            report.passed_cases = passed_cases
            report.failed_cases = failed_cases
            report.duration_ms = duration_ms
            report.finished_at = finished_at
            report.statistics = json.dumps({
                "total_steps": total_steps,
                "passed_steps": passed_steps,
                "failed_steps": failed_steps,
                "pass_rate": round(passed_steps / total_steps * 100, 2) if total_steps > 0 else 0,
            })

            self.db.commit()

            # 发送完成通知
            await manager.send_completion(
                report_id=report.id,
                status=report.status,
                total_cases=len(case_ids),
                passed_cases=passed_cases,
                failed_cases=failed_cases,
                duration_ms=duration_ms,
            )

            return report

        except Exception as e:
            # 整体执行失败
            report.status = "failed"
            report.error_message = str(e)
            report.finished_at = datetime.now()
            if report.started_at:
                report.duration_ms = int((report.finished_at - report.started_at).total_seconds() * 1000)

            self.db.commit()

            await manager.send_error(report.id, f"执行失败: {str(e)}")
            raise

    def _save_case_results(self, report_id: int, case_id: int, case_result):
        """
        保存用例执行结果

        Args:
            report_id: 报告ID
            case_id: 用例ID
            case_result: 用例结果对象
        """
        # TODO: 可以将详细结果保存到单独的结果表
        # 目前先存储在report的statistics字段中
        pass

    async def stop_execution(self, report_id: int) -> bool:
        """
        停止测试执行

        Args:
            report_id: 报告ID

        Returns:
            是否停止成功
        """
        try:
            report = self.db.query(TestReport).filter(TestReport.id == report_id).first()
            if not report:
                return False

            if report.status != "running":
                return False

            # 更新报告状态
            report.status = "stopped"
            report.finished_at = datetime.now()
            if report.started_at:
                report.duration_ms = int((report.finished_at - report.started_at).total_seconds() * 1000)

            self.db.commit()

            # TODO: 实际停止正在执行的测试
            # 这需要在TestEngine中添加停止机制

            # 发送停止通知
            await manager.send_completion(
                report_id=report_id,
                status="stopped",
                total_cases=report.total_cases,
                passed_cases=report.passed_cases,
                failed_cases=report.failed_cases,
                duration_ms=report.duration_ms,
            )

            return True

        except Exception as e:
            print(f"停止执行失败: {str(e)}")
            return False

    def get_execution_progress(self, report_id: int) -> Optional[Dict[str, Any]]:
        """
        获取执行进度

        Args:
            report_id: 报告ID

        Returns:
            进度信息
        """
        try:
            report = self.db.query(TestReport).filter(TestReport.id == report_id).first()
            if not report:
                return None

            return {
                "report_id": report.id,
                "status": report.status,
                "total_cases": report.total_cases,
                "passed_cases": report.passed_cases,
                "failed_cases": report.failed_cases,
                "skipped_cases": report.skipped_cases,
                "total_steps": report.total_steps,
                "passed_steps": report.passed_steps,
                "failed_steps": report.failed_steps,
                "duration_ms": report.duration_ms,
                "started_at": report.started_at.isoformat() if report.started_at else None,
                "finished_at": report.finished_at.isoformat() if report.finished_at else None,
                "error_message": report.error_message,
            }

        except Exception as e:
            print(f"获取执行进度失败: {str(e)}")
            return None

    def close(self):
        """关闭资源"""
        if self.test_engine:
            self.test_engine.close()
