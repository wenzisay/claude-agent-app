"""
FastAPI 主应用
提供 REST API 和 WebSocket 接口
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import json
import logging
from pathlib import Path

from agent import ClaudeAgent, session_manager

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建 FastAPI 应用
app = FastAPI(
    title="Claude Agent API",
    description="基于 Claude Agent SDK 的智能体 API",
    version="1.0.0"
)

# CORS 中间件配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该指定具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ===== 数据模型 =====

class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    prompt: str
    session_id: Optional[str] = None
    system_prompt: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    session_id: str


class SessionCreateRequest(BaseModel):
    system_prompt: Optional[str] = None
    max_turns: Optional[int] = None


class SessionResponse(BaseModel):
    session_id: str
    message: str


# ===== REST API 路由 =====

@app.get("/")
async def root():
    """根路径"""
    return {
        "name": "Claude Agent API",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "running"
    }


@app.post("/api/v1/session", response_model=SessionResponse)
async def create_session(request: SessionCreateRequest):
    """
    创建新会话

    - system_prompt: 可选的系统提示词
    - max_turns: 可选的最大对话轮次
    """
    try:
        kwargs = {}
        if request.system_prompt:
            kwargs["system_prompt"] = request.system_prompt
        if request.max_turns:
            kwargs["max_turns"] = request.max_turns

        session_id = session_manager.create_session(**kwargs)

        logger.info(f"创建新会话: {session_id}")

        return SessionResponse(
            session_id=session_id,
            message="会话创建成功"
        )
    except Exception as e:
        logger.error(f"创建会话失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"创建会话失败: {str(e)}")


@app.post("/api/v1/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    单次对话（非流式）

    - prompt: 用户输入
    - session_id: 会话 ID（可选，不提供则创建新会话）
    - system_prompt: 系统提示词（可选）
    """
    try:
        # 获取或创建会话
        agent: ClaudeAgent
        if request.session_id:
            agent = session_manager.get_session(request.session_id)
            if not agent:
                raise HTTPException(status_code=404, detail="会话不存在")

            # 更新系统提示词（如果提供）
            if request.system_prompt:
                agent.update_system_prompt(request.system_prompt)
        else:
            session_id = session_manager.create_session(
                system_prompt=request.system_prompt
            )
            agent = session_manager.get_session(session_id)

        # 查询 Claude
        response = await agent.query(request.prompt)

        return ChatResponse(
            response=response,
            session_id=request.session_id or session_id
        )
    except Exception as e:
        logger.error(f"对话请求失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"请求失败: {str(e)}")


@app.delete("/api/v1/session/{session_id}")
async def delete_session(session_id: str):
    """
    删除会话
    """
    try:
        await session_manager.close_session(session_id)
        logger.info(f"删除会话: {session_id}")
        return {"message": "会话已删除"}
    except Exception as e:
        logger.error(f"删除会话失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"删除会话失败: {str(e)}")


@app.get("/api/v1/sessions")
async def list_sessions():
    """
    列出所有活动会话
    """
    return {
        "sessions": list(session_manager.sessions.keys()),
        "count": len(session_manager.sessions)
    }


# ===== WebSocket 路由 =====

@app.websocket("/ws/v1/chat")
async def websocket_chat(websocket: WebSocket):
    """
    WebSocket 流式对话接口

    消息格式:
    - 客户端 -> 服务端: {"type": "message|close", "data": {...}}
    - 服务端 -> 客户端: {"type": "response|chunk|error|closed", "data": {...}}

    message 消息示例:
    {
        "type": "message",
        "data": {
            "prompt": "你好",
            "session_id": "session_1"  // 可选
        }
    }
    """
    await websocket.accept()
    logger.info("WebSocket 连接已建立")

    session_id = None
    agent = None

    try:
        while True:
            # 接收客户端消息
            data = await websocket.receive_text()
            message = json.loads(data)

            msg_type = message.get("type")
            msg_data = message.get("data", {})

            if msg_type == "message":
                # 处理对话消息
                prompt = msg_data.get("prompt", "")
                requested_session_id = msg_data.get("session_id")

                if not prompt:
                    await websocket.send_json({
                        "type": "error",
                        "data": {"message": "prompt 不能为空"}
                    })
                    continue

                try:
                    # 获取或创建会话
                    if requested_session_id:
                        agent = session_manager.get_session(requested_session_id)
                        if not agent:
                            await websocket.send_json({
                                "type": "error",
                                "data": {"message": f"会话不存在: {requested_session_id}"}
                            })
                            continue
                        session_id = requested_session_id
                    else:
                        # 创建新会话
                        session_id = session_manager.create_session()
                        agent = session_manager.get_session(session_id)

                    # 发送会话 ID
                    await websocket.send_json({
                        "type": "session",
                        "data": {"session_id": session_id}
                    })

                    # 流式响应
                    full_response = ""
                    async for chunk in agent.query_stream(prompt):
                        full_response += chunk
                        await websocket.send_json({
                            "type": "chunk",
                            "data": {
                                "chunk": chunk,
                                "partial": full_response
                            }
                        })

                    # 发送完整响应
                    await websocket.send_json({
                        "type": "response",
                        "data": {
                            "response": full_response,
                            "session_id": session_id
                        }
                    })

                except Exception as e:
                    logger.error(f"WebSocket 消息处理失败: {str(e)}")
                    await websocket.send_json({
                        "type": "error",
                        "data": {"message": f"处理失败: {str(e)}"}
                    })

            elif msg_type == "close":
                # 关闭连接
                await websocket.send_json({
                    "type": "closed",
                    "data": {"message": "连接已关闭"}
                })
                break

            else:
                await websocket.send_json({
                    "type": "error",
                    "data": {"message": f"未知的消息类型: {msg_type}"}
                })

    except WebSocketDisconnect:
        logger.info("WebSocket 连接已断开")
    except Exception as e:
        logger.error(f"WebSocket 错误: {str(e)}")
    finally:
        # 清理会话
        if session_id:
            await session_manager.close_session(session_id)
        logger.info("WebSocket 会话已清理")


# ===== 启动脚本 =====

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
