"""LangChain 大模型调用服务 - 支持 DeepSeek / Qwen，无 Key 时自动 fallback 到 mock"""
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from config import config

# 模型定义
MODEL_DEFINITIONS = {
    "deepseek": {
        "id": "deepseek-chat",
        "name": "DeepSeek",
        "provider": "DeepSeek",
        "api_key": config.DEEPSEEK_API_KEY,
        "base_url": config.DEEPSEEK_BASE_URL,
        "model": config.DEEPSEEK_MODEL,
    },
    "qwen": {
        "id": "qwen-plus",
        "name": "通义千问",
        "provider": "Alibaba Cloud",
        "api_key": config.QWEN_API_KEY,
        "base_url": config.QWEN_BASE_URL,
        "model": config.QWEN_MODEL,
    },
}

SYSTEM_PROMPT = """你是一个多功能智能助手，可以回答用户的各种问题。
请用中文回复，保持回复简洁、准确、友好。
如果用户询问你的身份，请说明你是一个基于大模型的智能助手。"""


def is_mock_mode() -> bool:
    """检查是否需要 mock 模式（无任何有效 API Key）"""
    return not any(
        m["api_key"] and "your-" not in m["api_key"]
        for m in MODEL_DEFINITIONS.values()
    )


def get_available_models() -> list[dict]:
    """获取可用模型列表"""
    models = []
    for key, m in MODEL_DEFINITIONS.items():
        available = bool(m["api_key"] and "your-" not in m["api_key"])
        models.append({
            "id": m["id"],
            "name": m["name"],
            "provider": m["provider"],
            "available": available,
        })
    # mock 模式下也显示模型，标记为不可用
    if not any(m["available"] for m in models):
        for m in models:
            m["available"] = False
    return models


def _resolve_model_config(model_type: str | None) -> dict:
    """根据模型类型解析配置"""
    if model_type is None:
        model_type = config.DEFAULT_LLM

    # 支持同时用 id (如 deepseek-chat) 或 key (如 deepseek) 查找
    for key, m in MODEL_DEFINITIONS.items():
        if model_type in (key, m["id"]):
            if not m["api_key"] or "your-" in m["api_key"]:
                raise ValueError(
                    f"模型 {m['name']} 的 API Key 未配置，"
                    f"请在 flask-api/.env 中填写对应的 API Key"
                )
            return m

    raise ValueError(f"未知的模型类型: {model_type}")


def chat_with_llm(message: str, model_type: str | None = None) -> str:
    """
    调用大模型生成回复。
    如果 API Key 未配置，自动 fallback 到 mock 模式。

    Args:
        message: 用户消息
        model_type: 模型类型 (deepseek/qwen 或其 id)，为 None 时使用 DEFAULT_LLM

    Returns:
        模型回复文本
    """
    # --- Mock 模式：无 API Key 时回退 ---
    if is_mock_mode():
        return _mock_reply(message)

    model_config = _resolve_model_config(model_type)

    llm = ChatOpenAI(
        base_url=model_config["base_url"],
        api_key=model_config["api_key"],
        model=model_config["model"],
        timeout=config.LLM_TIMEOUT,
        temperature=0.7,
    )

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=message),
    ]

    response = llm.invoke(messages)
    return response.content


def _mock_reply(message: str) -> str:
    """Mock 模式下的预设回复（演示用）"""
    if any(w in message for w in ["你好", "嗨", "hello", "hi"]):
        return "你好！我是多功能智能助手 🤖\n\n目前处于 **Mock 模式**（未配置大模型 API Key）。配置方法：\n1. 编辑 `flask-api/.env`\n2. 填写 `DEEPSEEK_API_KEY` 或 `QWEN_API_KEY`\n3. 重启后端即可使用真实大模型对话\n\n有什么我可以帮你的吗？"
    if any(w in message for w in ["天气"]):
        return "[Mock] 抱歉，我暂时无法查询实时天气。请配置 API Key 后使用真实大模型获取天气信息。"
    if any(w in message for w in ["再见", "拜拜", "bye"]):
        return "再见！期待下次与你交流 👋"
    if "?" in message or "？" in message or any(w in message for w in ["什么", "怎么", "如何", "为什么"]):
        return f"[Mock 回复] 关于「{message[:30]}...」这个问题，在真实大模型模式下我会给出详细解答。\n\n当前为演示模式，请配置 API Key 解锁完整能力。"
    if len(message) < 10:
        return f"收到你的消息：「{message}」\n\n💡 提示：当前为 Mock 演示模式。配置 DeepSeek 或 Qwen 的 API Key 后即可体验真实 AI 对话。"
    return f"收到你的消息。\n\n> {message[:50]}{'...' if len(message) > 50 else ''}\n\n---\n💡 **Mock 模式** — 后端运行正常，但未配置大模型 API Key。请在 `flask-api/.env` 中填写真实的 API Key 以启用智能对话。"
