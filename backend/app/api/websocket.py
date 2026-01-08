"""
WebSocket API路由
提供WebSocket连接端点用于实时推送测试执行进度
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.websocket import manager

router = APIRouter()


@router.websocket("/ws/reports/{report_id}")
async def websocket_report_updates(
    report_id: int,
    websocket: WebSocket,
    db: Session = Depends(get_db),
):
    """
    WebSocket端点 - 订阅报告实时更新

    连接URL格式: ws://host/api/v1/ws/reports/{report_id}

    消息类型:
    - progress: 执行进度更新
    - step_result: 步骤执行结果
    - case_result: 用例执行结果
    - completion: 执行完成通知
    - error: 错误消息

    Args:
        report_id: 报告ID
        websocket: WebSocket连接
        db: 数据库会话
    """
    await manager.connect(report_id, websocket)

    try:
        # 保持连接并处理客户端消息
        while True:
            # 接收客户端消息（可以用于心跳、控制命令等）
            data = await websocket.receive_json()

            # 处理客户端消息
            message_type = data.get("type")

            if message_type == "ping":
                # 心跳响应
                await websocket.send_json({"type": "pong"})
            elif message_type == "get_progress":
                # 客户端请求当前进度
                # 可以从数据库或缓存中获取当前进度
                await websocket.send_json({
                    "type": "progress_response",
                    "data": {
                        "report_id": report_id,
                        # TODO: 从实际数据源获取进度
                    }
                })
            elif message_type == "pause":
                # 暂停执行（预留）
                await websocket.send_json({
                    "type": "pause_response",
                    "data": {"success": False, "message": "暂停功能暂未实现"}
                })
            elif message_type == "stop":
                # 停止执行（预留）
                await websocket.send_json({
                    "type": "stop_response",
                    "data": {"success": False, "message": "停止功能暂未实现"}
                })

    except WebSocketDisconnect:
        manager.disconnect(report_id, websocket)
    except Exception as e:
        # 发生错误，断开连接
        try:
            await manager.send_error(report_id, f"WebSocket错误: {str(e)}")
        except:
            pass
        manager.disconnect(report_id, websocket)
