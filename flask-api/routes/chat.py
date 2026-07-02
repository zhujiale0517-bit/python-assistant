"""API 路由层 - 登录、健康检查、对话、会话管理"""
from flask import Blueprint, request, jsonify, g
from sqlalchemy import text
from extensions import db
from models import User
from services.chat_service import chat, get_user_sessions, get_session_messages
from services.llm_service import get_available_models
from utils.auth import generate_token, token_required

chat_bp = Blueprint("chat", __name__)


# ============================================================
# 健康检查
# ============================================================
@chat_bp.route("/api/health", methods=["GET"])
def health_check():
    """检查服务器和数据库连接状态"""
    try:
        db.session.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"
    return jsonify({
        "status": "ok",
        "database": db_status,
    })


# ============================================================
# 用户登录
# ============================================================
@chat_bp.route("/api/login", methods=["POST"])
def login():
    """用户名密码登录，返回 JWT Token"""
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "请提供 JSON 请求体"}), 400

    username = data.get("username", "").strip()
    password = data.get("password", "")

    if not username or not password:
        return jsonify({"error": "用户名和密码不能为空"}), 400

    user = User.query.filter_by(username=username).first()
    if user is None or not user.check_password(password):
        return jsonify({"error": "用户名或密码错误"}), 401

    token = generate_token(user)
    return jsonify({
        "token": token,
        "user": user.to_dict(),
    })


# ============================================================
# 可用模型列表
# ============================================================
@chat_bp.route("/api/models", methods=["GET"])
@token_required
def list_models():
    """返回已配置的可用大模型列表"""
    models = get_available_models()
    return jsonify(models)


# ============================================================
# 智能对话
# ============================================================
@chat_bp.route("/api/chat", methods=["POST"])
@token_required
def do_chat():
    """发送消息并获取 AI 回复"""
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "请提供 JSON 请求体"}), 400

    message = data.get("message", "").strip()
    if not message:
        return jsonify({"error": "消息不能为空"}), 400

    session_id = data.get("session_id")       # None 表示新建会话
    model = data.get("model")                 # None 使用默认模型

    try:
        result = chat(
            user_id=g.current_user.id,
            session_id=session_id,
            message=message,
            model=model,
        )
        return jsonify(result)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"大模型调用失败: {str(e)}"}), 500


# ============================================================
# 会话列表
# ============================================================
@chat_bp.route("/api/sessions", methods=["GET"])
@token_required
def list_sessions():
    """获取当前用户的会话列表"""
    sessions = get_user_sessions(g.current_user.id)
    return jsonify(sessions)


# ============================================================
# 会话消息历史
# ============================================================
@chat_bp.route("/api/sessions/<int:session_id>/messages", methods=["GET"])
@token_required
def session_messages(session_id):
    """获取指定会话的消息历史（仅限当前用户）"""
    from models import Session
    session = Session.query.filter_by(id=session_id, user_id=g.current_user.id).first()
    if not session:
        return jsonify({"error": "会话不存在或不属于当前用户"}), 404

    messages = get_session_messages(session_id)
    return jsonify({
        "session": session.to_dict(),
        "messages": messages,
    })
