"""
报告服务
负责测试报告的查询、统计和导出
"""
import json
from typing import List, Optional, Dict, Any, Tuple
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_

from app.models import TestReport, Project


class ReportService:
    """报告服务类"""

    def __init__(self, db: Session):
        """
        初始化服务

        Args:
            db: 数据库会话
        """
        self.db = db

    def get_report(self, report_id: int) -> Optional[TestReport]:
        """
        获取报告详情

        Args:
            report_id: 报告ID

        Returns:
            报告对象
        """
        return self.db.query(TestReport).filter(TestReport.id == report_id).first()

    def list_reports(
        self,
        project_id: Optional[int] = None,
        status: Optional[str] = None,
        execution_type: Optional[str] = None,
        schedule_id: Optional[int] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        skip: int = 0,
        limit: int = 20,
    ) -> Tuple[List[TestReport], int]:
        """
        获取报告列表

        Args:
            project_id: 项目ID
            status: 报告状态
            execution_type: 执行类型
            schedule_id: 定时任务ID
            start_date: 开始日期
            end_date: 结束日期
            skip: 跳过条数
            limit: 返回条数

        Returns:
            (报告列表, 总数)
        """
        query = self.db.query(TestReport)

        if project_id is not None:
            query = query.filter(TestReport.project_id == project_id)

        if status is not None:
            query = query.filter(TestReport.status == status)

        if execution_type is not None:
            query = query.filter(TestReport.execution_type == execution_type)

        if schedule_id is not None:
            query = query.filter(TestReport.schedule_id == schedule_id)

        if start_date:
            query = query.filter(TestReport.started_at >= start_date)

        if end_date:
            query = query.filter(TestReport.started_at <= end_date)

        # 按开始时间倒序
        query = query.order_by(TestReport.started_at.desc())

        total = query.count()
        reports = query.offset(skip).limit(limit).all()

        return reports, total

    def get_report_statistics(self, report_id: int) -> Optional[Dict[str, Any]]:
        """
        获取报告统计信息

        Args:
            report_id: 报告ID

        Returns:
            统计信息字典
        """
        report = self.get_report(report_id)
        if not report:
            return None

        # 解析统计JSON
        try:
            statistics = json.loads(report.statistics) if report.statistics else {}
        except json.JSONDecodeError:
            statistics = {}

        # 计算通过率
        pass_rate = 0
        if report.total_steps > 0:
            pass_rate = round(report.passed_steps / report.total_steps * 100, 2)

        case_pass_rate = 0
        if report.total_cases > 0:
            case_pass_rate = round(report.passed_cases / report.total_cases * 100, 2)

        return {
            "report_id": report.id,
            "total_cases": report.total_cases,
            "passed_cases": report.passed_cases,
            "failed_cases": report.failed_cases,
            "skipped_cases": report.skipped_cases,
            "case_pass_rate": case_pass_rate,
            "total_steps": report.total_steps,
            "passed_steps": report.passed_steps,
            "failed_steps": report.failed_steps,
            "step_pass_rate": pass_rate,
            "duration_ms": report.duration_ms,
            "duration_seconds": round(report.duration_ms / 1000, 2),
            "status": report.status,
            "started_at": report.started_at.isoformat() if report.started_at else None,
            "finished_at": report.finished_at.isoformat() if report.finished_at else None,
        }

    def get_project_statistics(
        self,
        project_id: int,
        days: int = 7,
    ) -> Optional[Dict[str, Any]]:
        """
        获取项目统计信息

        Args:
            project_id: 项目ID
            days: 统计天数

        Returns:
            项目统计信息
        """
        # 计算时间范围
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)

        # 查询指定时间范围内的报告
        reports = (
            self.db.query(TestReport)
            .filter(
                and_(
                    TestReport.project_id == project_id,
                    TestReport.started_at >= start_date,
                    TestReport.started_at <= end_date,
                )
            )
            .all()
        )

        if not reports:
            return {
                "project_id": project_id,
                "days": days,
                "total_reports": 0,
                "total_cases": 0,
                "passed_cases": 0,
                "failed_cases": 0,
                "pass_rate": 0,
                "total_duration_ms": 0,
                "avg_duration_ms": 0,
                "daily_stats": [],
            }

        # 统计总数
        total_reports = len(reports)
        total_cases = sum(r.total_cases for r in reports)
        passed_cases = sum(r.passed_cases for r in reports)
        failed_cases = sum(r.failed_cases for r in reports)
        total_duration_ms = sum(r.duration_ms for r in reports)
        avg_duration_ms = total_duration_ms // total_reports if total_reports > 0 else 0

        pass_rate = round(passed_cases / total_cases * 100, 2) if total_cases > 0 else 0

        # 按天统计
        daily_stats = []
        for i in range(days):
            day = end_date - timedelta(days=i)
            day_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
            day_end = day.replace(hour=23, minute=59, second=59, microsecond=999999)

            day_reports = [
                r for r in reports
                if day_start <= r.started_at <= day_end
            ]

            if day_reports:
                daily_stats.append({
                    "date": day_start.strftime("%Y-%m-%d"),
                    "total_reports": len(day_reports),
                    "passed_cases": sum(r.passed_cases for r in day_reports),
                    "failed_cases": sum(r.failed_cases for r in day_reports),
                    "pass_rate": round(
                        sum(r.passed_cases for r in day_reports) /
                        max(sum(r.total_cases for r in day_reports), 1) * 100, 2
                    ),
                })
            else:
                daily_stats.append({
                    "date": day_start.strftime("%Y-%m-%d"),
                    "total_reports": 0,
                    "passed_cases": 0,
                    "failed_cases": 0,
                    "pass_rate": 0,
                })

        return {
            "project_id": project_id,
            "days": days,
            "total_reports": total_reports,
            "total_cases": total_cases,
            "passed_cases": passed_cases,
            "failed_cases": failed_cases,
            "pass_rate": pass_rate,
            "total_duration_ms": total_duration_ms,
            "avg_duration_ms": avg_duration_ms,
            "daily_stats": list(reversed(daily_stats)),
        }

    def delete_report(self, report_id: int) -> bool:
        """
        删除报告

        Args:
            report_id: 报告ID

        Returns:
            是否删除成功
        """
        report = self.get_report(report_id)
        if not report:
            return False

        self.db.delete(report)
        self.db.commit()

        return True

    def export_report(
        self,
        report_id: int,
        format: str = "json",
        include_details: bool = True,
    ) -> Optional[Dict[str, Any]]:
        """
        导出报告

        Args:
            report_id: 报告ID
            format: 导出格式（json/html）
            include_details: 是否包含详情

        Returns:
            导出的报告数据
        """
        report = self.get_report(report_id)
        if not report:
            return None

        statistics = self.get_report_statistics(report_id)

        export_data = {
            "report": {
                "id": report.id,
                "name": report.name,
                "project_id": report.project_id,
                "environment_id": report.environment_id,
                "execution_type": report.execution_type,
                "status": report.status,
                "started_at": report.started_at.isoformat() if report.started_at else None,
                "finished_at": report.finished_at.isoformat() if report.finished_at else None,
                "duration_ms": report.duration_ms,
            },
            "statistics": statistics,
            "summary": {
                "total_cases": report.total_cases,
                "passed_cases": report.passed_cases,
                "failed_cases": report.failed_cases,
                "skipped_cases": report.skipped_cases,
                "total_steps": report.total_steps,
                "passed_steps": report.passed_steps,
                "failed_steps": report.failed_steps,
            },
        }

        if include_details:
            # TODO: 添加详细的步骤结果
            export_data["details"] = {
                "case_results": [],
                # 这里可以从test_results表获取详细结果
            }

        return export_data
