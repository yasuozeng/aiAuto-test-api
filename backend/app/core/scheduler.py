"""
任务调度器
基于APScheduler实现定时任务调度功能
"""
import asyncio
from typing import Dict, Callable, Optional, List
from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.jobstores.memory import MemoryJobStore
from apscheduler.executors.asyncio import AsyncIOExecutor

from sqlalchemy.orm import Session
from app.models import Schedule, TestReport


class TaskScheduler:
    """任务调度器类"""

    def __init__(self):
        """初始化任务调度器"""
        # 配置调度器
        jobstores = {
            'default': MemoryJobStore()
        }
        executors = {
            'default': AsyncIOExecutor()
        }
        job_defaults = {
            'coalesce': True,  # 合并多个积压的任务
            'max_instances': 1,  # 同一任务最多1个实例运行
            'misfire_grace_time': 60  # 错过执行时间的宽限时间（秒）
        }

        self.scheduler = AsyncIOScheduler(
            jobstores=jobstores,
            executors=executors,
            job_defaults=job_defaults,
            timezone='Asia/Shanghai'
        )

        # 任务执行函数映射
        self.job_functions: Dict[str, Callable] = {}

        self.is_running = False

    def start(self):
        """启动调度器"""
        if not self.is_running:
            self.scheduler.start()
            self.is_running = True
            print("任务调度器已启动")

    def shutdown(self, wait: bool = True):
        """
        关闭调度器

        Args:
            wait: 是否等待正在执行的任务完成
        """
        if self.is_running:
            self.scheduler.shutdown(wait=wait)
            self.is_running = False
            print("任务调度器已关闭")

    def add_schedule(
        self,
        schedule_id: int,
        cron_expression: str,
        job_func: Callable,
        **kwargs
    ) -> bool:
        """
        添加定时任务

        Args:
            schedule_id: 调度任务ID
            cron_expression: Cron表达式
            job_func: 任务执行函数
            **kwargs: 传递给任务的额外参数

        Returns:
            是否添加成功
        """
        try:
            # 解析Cron表达式
            trigger = self._parse_cron(cron_expression)

            if trigger is None:
                return False

            # 存储任务函数
            self.job_functions[schedule_id] = job_func

            # 添加任务
            self.scheduler.add_job(
                func=self._wrap_job_func(schedule_id, job_func, kwargs),
                trigger=trigger,
                id=f"schedule_{schedule_id}",
                name=f"Schedule_{schedule_id}",
                replace_existing=True
            )

            print(f"定时任务已添加: ID={schedule_id}, Cron={cron_expression}")
            return True

        except Exception as e:
            print(f"添加定时任务失败: {str(e)}")
            return False

    def remove_schedule(self, schedule_id: int) -> bool:
        """
        移除定时任务

        Args:
            schedule_id: 调度任务ID

        Returns:
            是否移除成功
        """
        try:
            job_id = f"schedule_{schedule_id}"

            # 检查任务是否存在
            if self.scheduler.get_job(job_id):
                self.scheduler.remove_job(job_id)

                # 移除函数引用
                if schedule_id in self.job_functions:
                    del self.job_functions[schedule_id]

                print(f"定时任务已移除: ID={schedule_id}")
                return True
            else:
                print(f"定时任务不存在: ID={schedule_id}")
                return False

        except Exception as e:
            print(f"移除定时任务失败: {str(e)}")
            return False

    def update_schedule(
        self,
        schedule_id: int,
        cron_expression: str,
        job_func: Optional[Callable] = None,
        **kwargs
    ) -> bool:
        """
        更新定时任务

        Args:
            schedule_id: 调度任务ID
            cron_expression: 新的Cron表达式
            job_func: 新的任务函数（可选）
            **kwargs: 传递给任务的额外参数

        Returns:
            是否更新成功
        """
        try:
            # 先移除旧任务
            self.remove_schedule(schedule_id)

            # 添加新任务
            return self.add_schedule(schedule_id, cron_expression, job_func, **kwargs)

        except Exception as e:
            print(f"更新定时任务失败: {str(e)}")
            return False

    def pause_schedule(self, schedule_id: int) -> bool:
        """
        暂停定时任务

        Args:
            schedule_id: 调度任务ID

        Returns:
            是否暂停成功
        """
        try:
            job_id = f"schedule_{schedule_id}"
            job = self.scheduler.get_job(job_id)

            if job:
                self.scheduler.pause_job(job_id)
                print(f"定时任务已暂停: ID={schedule_id}")
                return True
            else:
                print(f"定时任务不存在: ID={schedule_id}")
                return False

        except Exception as e:
            print(f"暂停定时任务失败: {str(e)}")
            return False

    def resume_schedule(self, schedule_id: int) -> bool:
        """
        恢复定时任务

        Args:
            schedule_id: 调度任务ID

        Returns:
            是否恢复成功
        """
        try:
            job_id = f"schedule_{schedule_id}"
            job = self.scheduler.get_job(job_id)

            if job:
                self.scheduler.resume_job(job_id)
                print(f"定时任务已恢复: ID={schedule_id}")
                return True
            else:
                print(f"定时任务不存在: ID={schedule_id}")
                return False

        except Exception as e:
            print(f"恢复定时任务失败: {str(e)}")
            return False

    def get_next_run_time(self, schedule_id: int) -> Optional[datetime]:
        """
        获取任务下次执行时间

        Args:
            schedule_id: 调度任务ID

        Returns:
            下次执行时间，如果任务不存在返回None
        """
        try:
            job_id = f"schedule_{schedule_id}"
            job = self.scheduler.get_job(job_id)

            if job and job.next_run_time:
                return job.next_run_time
            return None

        except Exception as e:
            print(f"获取下次执行时间失败: {str(e)}")
            return None

    def get_job_status(self, schedule_id: int) -> Optional[Dict]:
        """
        获取任务状态

        Args:
            schedule_id: 调度任务ID

        Returns:
            任务状态字典
        """
        try:
            job_id = f"schedule_{schedule_id}"
            job = self.scheduler.get_job(job_id)

            if job:
                return {
                    "id": schedule_id,
                    "name": job.name,
                    "next_run_time": job.next_run_time,
                    "enabled": not job.next_run_time is None,
                }
            return None

        except Exception as e:
            print(f"获取任务状态失败: {str(e)}")
            return None

    def get_all_jobs(self) -> List[Dict]:
        """
        获取所有任务状态

        Returns:
            任务状态列表
        """
        jobs = []
        for job in self.scheduler.get_jobs():
            # 从job_id中提取schedule_id
            schedule_id = int(job.name.split("_")[1])
            jobs.append({
                "id": schedule_id,
                "name": job.name,
                "next_run_time": job.next_run_time,
            })
        return jobs

    def _parse_cron(self, cron_expression: str) -> Optional[CronTrigger]:
        """
        解析Cron表达式

        Args:
            cron_expression: Cron表达式
                格式: 分 时 日 月 周
                例如: "0 2 * * *" 表示每天凌晨2点执行

        Returns:
            CronTrigger对象，解析失败返回None
        """
        try:
            parts = cron_expression.split()
            if len(parts) != 5:
                print(f"Cron表达式格式错误: {cron_expression}")
                return None

            minute, hour, day, month, day_of_week = parts

            return CronTrigger(
                minute=minute,
                hour=hour,
                day=day,
                month=month,
                day_of_week=day_of_week,
                timezone='Asia/Shanghai'
            )

        except Exception as e:
            print(f"解析Cron表达式失败: {str(e)}")
            return None

    def _wrap_job_func(
        self,
        schedule_id: int,
        job_func: Callable,
        kwargs: Dict
    ) -> Callable:
        """
        包装任务函数，添加错误处理

        Args:
            schedule_id: 调度任务ID
            job_func: 原始任务函数
            kwargs: 传递给任务的参数

        Returns:
            包装后的函数
        """
        async def wrapped():
            try:
                print(f"执行定时任务: ID={schedule_id}, 时间={datetime.now()}")
                await job_func(**kwargs)
                print(f"定时任务执行完成: ID={schedule_id}")
            except Exception as e:
                print(f"定时任务执行失败: ID={schedule_id}, 错误={str(e)}")

        return wrapped


# 全局调度器实例
scheduler = TaskScheduler()
