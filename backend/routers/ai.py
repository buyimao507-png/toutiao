import json
import logging
from typing import AsyncGenerator

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_config import get_db
from config.settings import AI_API_ENDPOINT, AI_API_KEY, AI_MODEL
from models.extras import AIChatRecord
from models.users import User
from utils.auth import get_current_user
from utils.response import success_response

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/ai", tags=["ai"])


@router.get("/history")
async def ai_history(
    limit: int = 20,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    stmt = (
        select(AIChatRecord)
        .where(AIChatRecord.user_id == user.id)
        .order_by(AIChatRecord.id.desc())
        .limit(min(limit, 50))
    )
    rows = (await db.execute(stmt)).scalars().all()
    return success_response(
        message="获取AI对话历史成功",
        data={"list": [{"message": r.message, "response": r.response, "id": r.id} for r in reversed(rows)]},
    )


@router.post("/chat")
async def ai_chat(
    request: Request,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not AI_API_KEY or AI_API_KEY == "你自己的api":
        raise HTTPException(status_code=503, detail="AI 服务未配置，请在服务端 .env 中设置 AI_API_KEY")
    try:
        body = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="请求体不是合法 JSON")
    question = str(body.get("message", "")).strip()
    if not question or len(question) > 4000:
        raise HTTPException(status_code=400, detail="问题不能为空且不能超过4000字")

    payload = {
        "model": AI_MODEL,
        "messages": [{"role": "user", "content": question}],
        "stream": True,
    }
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {AI_API_KEY}",
        "X-DashScope-SSE": "enable",
    }

    async def stream_generator() -> AsyncGenerator[bytes, None]:
        full_answer = []
        try:
            async with httpx.AsyncClient(timeout=httpx.Timeout(120.0, connect=10.0)) as client:
                async with client.stream("POST", AI_API_ENDPOINT, json=payload, headers=headers) as resp:
                    if resp.status_code >= 400:
                        err_text = (await resp.aread()).decode("utf-8", errors="ignore")[:500]
                        yield f"data: {json.dumps({'error': f'AI 服务返回 {resp.status_code}: {err_text}'}, ensure_ascii=False)}\n\n".encode()
                        return
                    async for line in resp.aiter_lines():
                        if not line.startswith("data:"):
                            continue
                        data_str = line[5:].strip()
                        if data_str == "[DONE]":
                            break
                        try:
                            chunk = json.loads(data_str)
                        except json.JSONDecodeError:
                            continue
                        delta = ""
                        choices = chunk.get("choices") or []
                        if choices:
                            delta = (choices[0].get("delta") or {}).get("content") or ""
                        if not delta:
                            delta = (chunk.get("output") or {}).get("text") or ""
                        if delta:
                            full_answer.append(delta)
                            yield f"data: {json.dumps({'delta': delta}, ensure_ascii=False)}\n\n".encode()
        except Exception as e:
            logger.exception("AI 流式请求失败: %s", e)
            yield f"data: {json.dumps({'error': 'AI 服务连接失败'}, ensure_ascii=False)}\n\n".encode()
        finally:
            answer = "".join(full_answer).strip()
            if answer:
                db.add(AIChatRecord(user_id=user.id, message=question, response=answer))
                await db.commit()
            yield b"data: [DONE]\n\n"

    return StreamingResponse(
        stream_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
