"""
Claude Agent 封装层
处理与 Claude Agent SDK 的交互
"""

from claude_agent_sdk import ClaudeAgentOptions, ClaudeSDKClient, AssistantMessage, TextBlock
from claude_agent_sdk import ClaudeSDKError, ProcessError
import os
from typing import AsyncGenerator, Optional, Dict, Any
from dataclasses import dataclass, field


@dataclass
class Message:
    """消息数据结构"""
    role: str  # "user" 或 "assistant"
    content: str
    timestamp: float = field(default_factory=lambda: __import__('time').time())


class ClaudeAgent:
    """Claude 智能体客户端封装"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        system_prompt: str = "你是一个友好、乐于助人的 AI 助手。",
        max_turns: int = 10,
        allowed_tools: Optional[list] = None
    ):
        """
        初始化 Claude Agent

        Args:
            api_key: Anthropic API key（如果不提供，会从环境变量读取）
            system_prompt: 系统提示词
            max_turns: 最大对话轮次
            allowed_tools: 允许使用的工具列表
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("必须提供 ANTHROPIC_API_KEY")

        self.system_prompt = system_prompt
        self.max_turns = max_turns
        self.allowed_tools = allowed_tools

        # 配置选项
        self.options = ClaudeAgentOptions(
            system_prompt=system_prompt,
            max_turns=max_turns,
            allowed_tools=allowed_tools or [],
            permission_mode='acceptEdits',  # 自动接受文件编辑
        )

        self.client: Optional[ClaudeSDKClient] = None
        self._connected = False

    async def connect(self):
        """连接到 Claude"""
        if self._connected:
            return

        try:
            self.client = ClaudeSDKClient(options=self.options)
            await self.client.connect()
            self._connected = True
        except Exception as e:
            raise ClaudeSDKError(f"连接失败: {str(e)}")

    async def disconnect(self):
        """断开连接"""
        if self.client and self._connected:
            try:
                await self.client.close()
            except Exception:
                pass
            self._connected = False
            self.client = None

    async def query_stream(
        self,
        prompt: str
    ) -> AsyncGenerator[str, None]:
        """
        查询 Claude 并流式返回响应

        Args:
            prompt: 用户输入

        Yields:
            str: 流式响应的文本块
        """
        if not self._connected or not self.client:
            await self.connect()

        try:
            # 发送查询
            await self.client.query(prompt)

            # 接收响应流
            async for msg in self.client.receive_response():
                if isinstance(msg, AssistantMessage):
                    for block in msg.content:
                        if isinstance(block, TextBlock):
                            yield block.text
        except ProcessError as e:
            yield f"\n[错误] 进程失败: {str(e)}"
        except ClaudeSDKError as e:
            yield f"\n[错误] Claude SDK 错误: {str(e)}"
        except Exception as e:
            yield f"\n[错误] 未知错误: {str(e)}"

    async def query(self, prompt: str) -> str:
        """
        查询 Claude 并返回完整响应

        Args:
            prompt: 用户输入

        Returns:
            str: 完整响应文本
        """
        response_parts = []
        async for chunk in self.query_stream(prompt):
            response_parts.append(chunk)
        return ''.join(response_parts)

    def update_system_prompt(self, new_prompt: str):
        """更新系统提示词"""
        self.system_prompt = new_prompt
        self.options.system_prompt = new_prompt
        # 需要重新连接才能生效
        self._connected = False


class AgentSessionManager:
    """会话管理器 - 管理多个独立的对话会话"""

    def __init__(self):
        self.sessions: Dict[str, ClaudeAgent] = {}
        self.session_counter = 0

    def create_session(self, **kwargs) -> str:
        """创建新会话并返回会话 ID"""
        self.session_counter += 1
        session_id = f"session_{self.session_counter}"

        agent = ClaudeAgent(**kwargs)
        self.sessions[session_id] = agent

        return session_id

    def get_session(self, session_id: str) -> Optional[ClaudeAgent]:
        """获取指定会话"""
        return self.sessions.get(session_id)

    async def close_session(self, session_id: str):
        """关闭并删除会话"""
        agent = self.sessions.pop(session_id, None)
        if agent:
            await agent.disconnect()

    async def close_all(self):
        """关闭所有会话"""
        for session_id in list(self.sessions.keys()):
            await self.close_session(session_id)


# 全局会话管理器
session_manager = AgentSessionManager()
