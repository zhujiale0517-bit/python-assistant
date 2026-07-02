"""Token 鉴权工具"""
from functools import wraps
from datetime import datetime, timedelta, timezone
import jwt
from flask import request, jsonify, g
from config import config
from models import User


def generate_token(user: User) -> str:
    """为用户生成 JWT Token（7天有效期）"""
    payload = {
        "user_id": user.id,
        "username": user.username,
        "exp": datetime.now(timezone.utc) + timedelta(days=7),
        "iat": datetime.now(timezone.utc),
    }
    return jwt.encode(payload, config.SECRET_KEY, algorithm="HS256")


def token_required(f):
    """
    Token 鉴权装饰器。
    从 Authorization header 提取 Bearer token，
    验证后将 User 对象注入到被装饰函数。
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None

        # 从 Authorization header 中提取 token
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            token = auth_header[7:]

        if not token:
            return jsonify({"error": "未提供认证令牌"}), 401

        try:
            payload = jwt.decode(token, config.SECRET_KEY, algorithms=["HS256"])
            user = User.query.get(payload["user_id"])
            if user is None:
                return jsonify({"error": "用户不存在"}), 401
            g.current_user = user
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "令牌已过期，请重新登录"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "无效的认证令牌"}), 401

        return f(*args, **kwargs)

    return decorated
