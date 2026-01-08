"""
WebSocket连接管理器
用于实时推送测试执行进度和结果
"""
from typing import Dict, List, Set
from fastapi import WebSocket
import json
import asyncio


class ConnectionManager:
    """WebSocket连接管理器"""

    def __init__(self):
        """初始化连接管理器"""
        # 按report_id分组的活跃连接
        # {report_id: {websocket_client}}
        self.active_connections: Dict[int, Set[WebSocket]] = {}

    async def connect(self, report_id: int, websocket: WebSocket):
        """
        建立WebSocket连接

        Args:
            report_id: 报告ID
            websocket: WebSocket连接对象
        """
        await websocket.accept()

        if report_id not in self.active_connections:
            self.active_connections[report_id] = set()

        self.active_connections[report_id].add(websocket)

    def disconnect(self, report_id: int, websocket: WebSocket):
        """
        断开WebSocket连接

        Args:
            report_id: 报告ID
            websocket: WebSocket连接对象
        """
        if report_id in self.active_connections:
            self.active_connections[report_id].discard(websocket)

            # 如果该报告没有连接了，删除键
            if not self.active_connections[report_id]:
                del self.active_connections[report_id]

    async def send_personal_message(self, message: dict, websocket: WebSocket):
        """
        发送个人消息

        Args:
            message: 消息内容
            websocket: WebSocket连接对象
        """
        try:
            await websocket.send_json(message)
        except Exception as e:
            # 发送失败，可能是连接已断开
            pass

    async def broadcast(self, report_id: int, message: dict):
        """
        向指定报告的所有连接广播消息

        Args:
            report_id: 报告ID
            message: 消息内容
        """
        if report_id not in self.active_connections:
            return

        # 复制连接集合，避免在迭代过程中修改
        connections = self.active_connections[report_id].copy()

        # 向所有连接发送消息
        for connection in connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                # 发送失败，移除该连接
                self.disconnect(report_id, connection)

    async def send_progress(
        self,
        report_id: int,
        total_cases: int,
        completed_cases: int,
        total_steps: int,
        completed_steps: int,
        passed_steps: int,
        failed_steps: int,
        current_step: str = None,
    ):
        """
        发送执行进度更新

        Args:
            report_id: 报告ID
            total_cases: 总用例数
            completed_cases: 已完成用例数
            total_steps: 总步骤数
            completed_steps: 已完成步骤数
            passed_steps: 通过步骤数
            failed_steps: 失败步骤数
            current_step: 当前步骤名称
        """
        message = {
            "type": "progress",
            "data": {
                "report_id": report_id,
                "total_cases": total_cases,
                "completed_cases": completed_cases,
                "total_steps": total_steps,
                "completed_steps": completed_steps,
                "passed_steps": passed_steps,
                "failed_steps": failed_steps,
                "current_step": current_step,
            }
        }
        await self.broadcast(report_id, message)

    async def send_step_result(
        self,
        report_id: int,
        case_id: int,
        step_id: int,
        step_result: dict,
    ):
        """
        发送步骤执行结果

        Args:
            report_id: 报告ID
            case_id: 用例ID
            step_id: 步骤ID
            step_result: 步骤结果
        """
        message = {
            "type": "step_result",
            "data": {
                "report_id": report_id,
                "case_id": case_id,
                "step_id": step_id,
                "result": step_result,
            }
        }
        await self.broadcast(report_id, message)

    async def send_case_result(
        self,
        report_id: int,
        case_result: dict,
    ):
        """
        发送用例执行结果

        Args:
            report_id: 报告ID
            case_result: 用例结果
        """
        message = {
            "type": "case_result",
            "data": {
                "report_id": report_id,
                "result": case_result,
            }
        }
        await self.broadcast(report_id, message)

    async def send_completion(
        self,
        report_id: int,
        status: str,
        total_cases: int,
        passed_cases: int,
        failed_cases: int,
        duration_ms: int,
    ):
        """
        发送执行完成通知

        Args:
            report_id: 报告ID
            status: 最终状态
            total_cases: 总用例数
            passed_cases: 通过用例数
            failed_cases: 失败用例数
            duration_ms: 总耗时（毫秒）
        """
        message = {
            "type": "completion",
            "data": {
                "report_id": report_id,
                "status": status,
                "total_cases": total_cases,
                "passed_cases": passed_cases,
                "failed_cases": failed_cases,
                "duration_ms": duration_ms,
            }
        }
        await self.broadcast(report_id, message)

    async def send_error(
        self,
        report_id: int,
        error_message: str,
    ):
        """
        发送错误消息

        Args:
            report_id: 报告ID
            error_message: 错误信息
        """
        message = {
            "type": "error",
            "data": {
                "report_id": report_id,
                "error": error_message,
            }
        }
        await self.broadcast(report_id, message)

    def get_connection_count(self, report_id: int) -> int:
        """
        获取指定报告的连接数

        Args:
            report_id: 报告ID

        Returns:
            连接数量
        """
        return len(self.active_connections.get(report_id, set()))

    def get_all_connection_counts(self) -> Dict[int, int]:
        """
        获取所有报告的连接数

        Returns:
            {report_id: connection_count}
        """
        return {
            report_id: len(connections)
            for report_id, connections in self.active_connections.items()
        }


# 全局连接管理器实例
manager = ConnectionManager()
