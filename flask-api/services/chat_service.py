"""会话业务逻辑 - 串联 NLP 与 LLM，管理 MySQL 读写"""
from datetime import datetime
from extensions import db
from models import Session, Message
from services.llm_service import chat_with_llm, get_available_models as llm_get_models
from services.nlp_service import recognize_intent


def get_user_sessions(user_id: int) -> list[dict]:
    """获取用户的所有会话列表"""
    sessions = (
        Session.query
        .filter_by(user_id=user_id)
        .order_by(Session.updated_at.desc())
        .all()
    )
    return [s.to_dict() for s in sessions]


def get_session_messages(session_id: int) -> list[dict]:
    """获取指定会话的消息历史"""
    messages = (
        Message.query
        .filter_by(session_id=session_id)
        .order_by(Message.created_at.asc())
        .all()
    )
    return [m.to_dict() for m in messages]


def chat(user_id: int, session_id: int | None, message: str,
         model: str | None = None) -> dict:
    """
    处理一次对话：
    1. 创建或查找会话
    2. 保存用户消息
    3. 识别意图
    4. 调用 LLM 生成回复
    5. 保存助手消息
    6. 返回结果
    """
    # --- 处理会话 ---
    session = None
    if session_id:
        session = Session.query.filter_by(id=session_id, user_id=user_id).first()
        if not session:
            raise ValueError("会话不存在或不属于当前用户")

    if session is None:
        # 使用消息前20个字符作为会话标题
        title = message[:20] + ("..." if len(message) > 20 else "")
        session = Session(user_id=user_id, title=title, model=model)
        db.session.add(session)
        db.session.flush()  # 获取 session.id

    # --- 保存用户消息 ---
    user_msg = Message(
        session_id=session.id,
        role="user",
        content=message,
    )
    db.session.add(user_msg)

    # --- 意图识别 ---
    intent, confidence = recognize_intent(message)

    # --- 调用 LLM ---
    reply = chat_with_llm(message, model)

    # --- 保存助手消息 ---
    assistant_msg = Message(
        session_id=session.id,
        role="assistant",
        content=reply,
        model=model or "deepseek-chat",
        intent=intent,
    )
    db.session.add(assistant_msg)

    # --- 更新会话时间 ---
    session.updated_at = datetime.utcnow()

    db.session.commit()

    return {
        "session_id": session.id,
        "message": {
            "role": "assistant",
            "content": reply,
        },
        "intent": intent,
        "confidence": round(confidence, 4),
        "model": model or "deepseek-chat",
    }
