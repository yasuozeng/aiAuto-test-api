"""
定时任务服务
负责管理定时任务的CRUD和调度
"""
import json
from typing import List, Optional, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session

from app.models import Schedule, Project, Environment, TestReport
from app.core.scheduler import scheduler as task_scheduler


class ScheduleService:
    """定时任务服务类"""

    def __init__(self, db: Session):
        """
        初始化服务

        Args:
            db: 数据库会话
        """
        self.db = db

    def create_schedule(
        self,
        project_id: int,
        name: str,
        cron_expression: str,
        case_ids: List[int],
        environment_id: Optional[int] = None,
        notification_config: Optional[Dict[str, Any]] = None,
        created_by: Optional[int] = None,
    ) -> Schedule:
        """
        创建定时任务

        Args:
            project_id: 项目ID
            name: 任务名称
            cron_expression: Cron表达式
            case_ids: 用例ID列表
            environment_id: 环境ID
            notification_config: 通知配置
            created_by: 创建人ID

        Returns:
            创建的定时任务
        """
        schedule = Schedule(
            project_id=project_id,
            name=name,
            cron_expression=cron_expression,
            case_ids=json.dumps(case_ids),
            environment_id=environment_id,
            notification_config=json.dumps(notification_config or {}),
            created_by=created_by,
            is_enabled=False,  # 默认禁用
        )

        self.db.add(schedule)
        self.db.commit()
        self.db.refresh(schedule)

        return schedule

    def update_schedule(
        self,
        schedule_id: int,
        name: Optional[str] = None,
        cron_expression: Optional[str] = None,
        case_ids: Optional[List[int]] = None,
        environment_id: Optional[int] = None,
        notification_config: Optional[Dict[str, Any]] = None,
    ) -> Optional[Schedule]:
        """
        更新定时任务

        Args:
            schedule_id: 任务ID
            name: 任务名称
            cron_expression: Cron表达式
            case_ids: 用例ID列表
            environment_id: 环境ID
            notification_config: 通知配置

        Returns:
            更新后的任务
        """
        schedule = self.db.query(Schedule).filter(Schedule.id == schedule_id).first()
        if not schedule:
            return None

        if name is not None:
            schedule.name = name
        if cron_expression is not None:
            schedule.cron_expression = cron_expression
        if case_ids is not None:
            schedule.case_ids = json.dumps(case_ids)
        if environment_id is not None:
            schedule.environment_id = environment_id
        if notification_config is not None:
            schedule.notification_config = json.dumps(notification_config)

        schedule.updated_at = datetime.now()
        self.db.commit()
        self.db.refresh(schedule)

        # 如果任务已启用，需要重新调度
        if schedule.is_enabled:
            self._reschedule(schedule)

        return schedule

    def delete_schedule(self, schedule_id: int) -> bool:
        """
        删除定时任务

        Args:
            schedule_id: 任务ID

        Returns:
            是否删除成功
        """
        schedule = self.db.query(Schedule).filter(Schedule.id == schedule_id).first()
        if not schedule:
            return False

        # 如果任务已启用，先移除调度
        if schedule.is_enabled:
            task_scheduler.remove_schedule(schedule_id)

        self.db.delete(schedule)
        self.db.commit()

        return True

    def toggle_schedule(self, schedule_id: int, enabled: bool) -> Optional[Schedule]:
        """
        启用/禁用定时任务

        Args:
            schedule_id: 任务ID
            enabled: 是否启用

        Returns:
            更新后的任务
        """
        schedule = self.db.query(Schedule).filter(Schedule.id == schedule_id).first()
        if not schedule:
            return None

        schedule.is_enabled = enabled
        schedule.updated_at = datetime.now()
        self.db.commit()
        self.db.refresh(schedule)

        if enabled:
            # 启用调度
            self._schedule_task(schedule)
        else:
            # 禁用调度
            task_scheduler.remove_schedule(schedule_id)

        return schedule

    def get_schedule(self, schedule_id: int) -> Optional[Schedule]:
        """
        获取定时任务

        Args:
            schedule_id: 任务ID

        Returns:
            定时任务对象
        """
        return self.db.query(Schedule).filter(Schedule.id == schedule_id).first()

    def list_schedules(
        self,
        project_id: Optional[int] = None,
        is_enabled: Optional[bool] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[List[Schedule], int]:
        """
        获取定时任务列表

        Args:
            project_id: 项目ID（可选）
            is_enabled: 是否启用（可选）
            skip: 跳过条数
            limit: 返回条数

        Returns:
            (任务列表, 总数)
        """
        query = self.db.query(Schedule)

        if project_id is not None:
            query = query.filter(Schedule.project_id == project_id)

        if is_enabled is not None:
            query = query.filter(Schedule.is_enabled == is_enabled)

        total = query.count()
        schedules = query.order_by(Schedule.created_at.desc()).offset(skip).limit(limit).all()

        return schedules, total

    def get_schedule_detail(self, schedule_id: int) -> Optional[Dict[str, Any]]:
        """
        获取定时任务详情

        Args:
            schedule_id: 任务ID

        Returns:
            任务详情字典
        """
        schedule = self.get_schedule(schedule_id)
        if not schedule:
            return None

        # 获取下次执行时间
        next_run_time = task_scheduler.get_next_run_time(schedule_id)

        # 解析用例ID列表
        case_ids = json.loads(schedule.case_ids) if schedule.case_ids else []

        # 获取最近执行历史
        recent_reports = (
            self.db.query(TestReport)
            .filter(TestReport.schedule_id == schedule_id)
            .order_by(TestReport.created_at.desc())
            .limit(10)
            .all()
        )

        execution_history = []
        for report in recent_reports:
            execution_history.append({
                "report_id": report.id,
                "report_name": report.name,
                "status": report.status,
                "execution_time": report.started_at,
                "duration_ms": report.duration_ms,
                "passed_cases": report.passed_cases,
                "failed_cases": report.failed_cases,
            })

        return {
            "id": schedule.id,
            "project_id": schedule.project_id,
            "name": schedule.name,
            "cron_expression": schedule.cron_expression,
            "case_ids": case_ids,
            "environment_id": schedule.environment_id,
            "is_enabled": schedule.is_enabled,
            "next_run_time": next_run_time,
            "last_run_time": schedule.last_run_time,
            "notification_config": json.loads(schedule.notification_config) if schedule.notification_config else {},
            "created_by": schedule.created_by,
            "created_at": schedule.created_at,
            "updated_at": schedule.updated_at,
            "execution_history": execution_history,
        }

    def validate_cron(self, cron_expression: str) -> tuple[bool, Optional[str], List[datetime]]:
        """
        验证Cron表达式

        Args:
            cron_expression: Cron表达式

        Returns:
            (是否有效, 错误信息, 下次执行时间列表)
        """
        try:
            trigger = task_scheduler._parse_cron(cron_expression)
            if trigger is None:
                return False, "Cron表达式格式错误", []

            # 获取接下来5次执行时间
            from apscheduler.util import datetime_utcnow
            next_times = []
            next_time = datetime_utcnow()
            for _ in range(5):
                next_time = trigger.get_next_fire_time(None, next_time)
                if next_time:
                    next_times.append(next_time)
                else:
                    break

            return True, None, next_times

        except Exception as e:
            return False, str(e), []

    def _schedule_task(self, schedule: Schedule):
        """
        将任务添加到调度器

        Args:
            schedule: 定时任务对象
        """
        from app.services.execution_service import ExecutionService
        import asyncio

        async def execute_scheduled_task():
            """执行定时任务的函数"""
            # 创建新的数据库会话
            from app.core.database import SessionLocal
            db = SessionLocal()

            try:
                case_ids = json.loads(schedule.case_ids) if schedule.case_ids else []

                execution_service = ExecutionService(db)
                await execution_service.execute_test_cases(
                    case_ids=case_ids,
                    environment_id=schedule.environment_id or 0,
                    execution_name=f"[定时任务] {schedule.name}",
                    execution_type="scheduled",
                    schedule_id=schedule.id,
                )

                # 更新最后执行时间
                schedule.last_run_time = datetime.now()
                db.commit()

            except Exception as e:
                print(f"定时任务执行失败: {str(e)}")
            finally:
                db.close()

        # 添加到调度器
        task_scheduler.add_schedule(
            schedule_id=schedule.id,
            cron_expression=schedule.cron_expression,
            job_func=execute_scheduled_task,
        )

    def _reschedule(self, schedule: Schedule):
        """
        重新调度任务

        Args:
            schedule: 定时任务对象
        """
        # 先移除旧任务
        task_scheduler.remove_schedule(schedule.id)

        # 如果已启用，重新添加
        if schedule.is_enabled:
            self._schedule_task(schedule)
