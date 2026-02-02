#!/usr/bin/env python3
"""
API 测试脚本
"""

import asyncio
import httpx
import json

BASE_URL = "http://localhost:8000"


async def test_root():
    """测试根路径"""
    print("📍 测试根路径...")
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/")
        print(f"✅ 状态码: {response.status_code}")
        print(f"📄 响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
        print()


async def test_create_session():
    """测试创建会话"""
    print("📍 测试创建会话...")
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BASE_URL}/api/v1/session",
            json={"system_prompt": "你是一个数学专家"}
        )
        print(f"✅ 状态码: {response.status_code}")
        data = response.json()
        print(f"📄 响应: {json.dumps(data, indent=2, ensure_ascii=False)}")
        return data.get("session_id")
    print()


async def test_chat(session_id=None):
    """测试对话"""
    print("📍 测试对话...")
    async with httpx.AsyncClient(timeout=60.0) as client:
        payload = {
            "prompt": "请用一句话介绍你自己",
            "session_id": session_id
        }
        response = await client.post(
            f"{BASE_URL}/api/v1/chat",
            json=payload
        )
        print(f"✅ 状态码: {response.status_code}")
        data = response.json()
        print(f"📄 响应: {json.dumps(data, indent=2, ensure_ascii=False)}")
        print()


async def test_list_sessions():
    """测试列出会话"""
    print("📍 测试列出会话...")
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/api/v1/sessions")
        print(f"✅ 状态码: {response.status_code}")
        data = response.json()
        print(f"📄 响应: {json.dumps(data, indent=2, ensure_ascii=False)}")
    print()


async def test_websocket():
    """测试 WebSocket 连接"""
    print("📍 测试 WebSocket 连接...")
    print("   (流式响应将在 10 秒后自动断开)")

    import websockets

    async with websockets.connect("ws://localhost:8000/ws/v1/chat") as ws:
        print("✅ WebSocket 连接成功")

        # 发送消息
        message = {
            "type": "message",
            "data": {
                "prompt": "用简短的话解释量子计算"
            }
        }
        await ws.send(json.dumps(message))
        print("📤 已发送消息")

        # 接收响应
        async for msg in ws:
            data = json.loads(msg)
            print(f"📥 收到: {data['type']}")

            if data['type'] == 'chunk':
                print(f"   片段: {data['data']['chunk'][-50:]}...")
            elif data['type'] == 'response':
                print(f"   完整响应: {data['data']['response'][:100]}...")
                break

    print()


async def main():
    """运行所有测试"""
    print("=" * 60)
    print("Claude Agent API 测试")
    print("=" * 60)
    print()

    try:
        await test_root()

        session_id = await test_create_session()

        if session_id:
            await test_chat(session_id)

        await test_list_sessions()

        # 询问是否测试 WebSocket
        print("💡 提示: WebSocket 测试需要 websockets 库")
        print("   安装命令: pip install websockets")
        print()

        try:
            await asyncio.wait_for(test_websocket(), timeout=30.0)
        except asyncio.TimeoutError:
            print("⏰ WebSocket 测试超时")
        except Exception as e:
            print(f"⚠️  WebSocket 测试跳过: {e}")

    except httpx.ConnectError:
        print("❌ 错误: 无法连接到服务器")
        print("💡 请先运行: ./start.sh")
    except Exception as e:
        print(f"❌ 测试失败: {e}")

    print()
    print("=" * 60)
    print("测试完成")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
