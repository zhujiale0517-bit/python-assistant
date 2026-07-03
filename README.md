# 🤖 多功能智能助手

基于 **Flask + Vue 3** 的智能对话助手，支持多模型切换、意图识别、会话管理，适配 DeepSeek / 通义千问等大模型。

---

## 📸 功能概览

| 功能 | 说明 |
|------|------|
| 🔐 **JWT 认证** | 用户登录鉴权，Token 7 天有效期 |
| 💬 **智能对话** | 支持 DeepSeek、通义千问（Qwen）多模型切换 |
| 🧠 **意图识别** | 基于 sklearn + NLTK 的 NLP 意图分类（8 类意图） |
| 📋 **会话管理** | 多轮对话历史保存、会话切换 |
| 🎭 **Mock 模式** | 无需 API Key 即可演示，自动 fallback |
| 🏥 **健康检查** | 数据库连接状态监控 |

---

## 🏗️ 技术架构

```
┌──────────────────────────────────────────┐
│              Vue 3 前端                   │
│   LoginView  │  ChatView  │  ChatBubble  │
│        Axios + JWT Token 拦截器          │
└──────────────────┬───────────────────────┘
                   │  HTTP REST API
┌──────────────────▼───────────────────────┐
│            Flask 后端 (Python)            │
│                                           │
│  routes/chat.py     ◀── API 路由层        │
│  services/chat_service.py  ◀── 业务逻辑层  │
│  services/llm_service.py   ◀── LLM 调用层  │
│  services/nlp_service.py   ◀── 意图识别层  │
│  utils/auth.py       ◀── JWT 鉴权层       │
└──────────────────┬───────────────────────┘
                   │
┌──────────────────▼───────────────────────┐
│        MySQL 数据库 (day14_chat)          │
│   users  │  sessions  │  messages        │
└──────────────────────────────────────────┘
```

---

## 📂 项目结构

```
├── flask-api/                    # Flask 后端
│   ├── routes/
│   │   └── chat.py               # API 路由（6 个端点）
│   ├── services/
│   │   ├── chat_service.py       # 对话业务逻辑
│   │   ├── llm_service.py        # LangChain 大模型调用
│   │   └── nlp_service.py        # sklearn NLP 意图识别
│   ├── utils/
│   │   └── auth.py               # JWT Token 生成与校验
│   ├── sql/
│   │   └── schema.sql            # MySQL 建库脚本
│   └── scripts/
│       └── init_db.py            # 数据库初始化
│
├── vue-chat-demo/                # Vue 3 前端
│   └── src/
│       ├── views/
│       │   ├── LoginView.vue     # 登录页面
│       │   └── ChatView.vue      # 主聊天界面
│       ├── components/
│       │   └── ChatBubble.vue    # 聊天气泡组件
│       ├── api/
│       │   ├── chat.js           # 对话 API 封装
│       │   └── login.js          # 登录 API 封装
│       ├── router/
│       │   └── index.js          # 路由 + 鉴权守卫
│       ├── utils/
│       │   └── request.js        # Axios 拦截器
│       └── App.vue / main.js     # 入口
│
├── 启动后端.bat                   # 一键启动后端
├── 启动前端.bat                   # 一键启动前端
└── .gitignore
```

---

## 🚀 快速开始

### 环境要求

- **Python** 3.10+
- **Node.js** 18+
- **MySQL** 8.0+

### 1. 克隆仓库

```bash
git clone git@github.com:zhujiale0517-bit/python-assistant.git
cd python-assistant
```

### 2. 启动后端

```bash
cd flask-api

# 创建虚拟环境
python -m venv venv
venv\Scripts\activate      # Windows
# source venv/bin/activate  # macOS/Linux

# 安装依赖
pip install flask flask-cors sqlalchemy pymysql flask-sqlalchemy
pip install pyjwt langchain langchain-openai scikit-learn nltk

# 配置环境变量（可选，不配置则使用 Mock 模式）
# 编辑 flask-api/.env，填入 API Key：
#   DEEPSEEK_API_KEY=sk-xxxxxxxx
#   QWEN_API_KEY=sk-xxxxxxxx

# 初始化数据库
python scripts/init_db.py

# 启动服务 (http://127.0.0.1:8000)
python app.py
```

> 或直接双击 `启动后端.bat`

### 3. 启动前端

```bash
cd vue-chat-demo

# 安装依赖
npm install

# 启动开发服务器 (http://127.0.0.1:5173)
npm run dev
```

> 或直接双击 `启动前端.bat`

### 4. 访问应用

浏览器打开 **http://127.0.0.1:5173**

| 演示账号 | 密码 |
|----------|------|
| `admin`  | `123456` |

---

## 🔌 API 接口

所有需要认证的接口需在 Header 中携带 `Authorization: Bearer <token>`。

### 公开接口

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/api/health` | 健康检查（含数据库状态） |
| `POST` | `/api/login` | 用户登录，返回 JWT Token |

### 认证接口

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/api/models` | 获取可用模型列表 |
| `POST` | `/api/chat` | 发送消息，获取 AI 回复 |
| `GET` | `/api/sessions` | 获取当前用户会话列表 |
| `GET` | `/api/sessions/{id}/messages` | 获取指定会话消息历史 |

### 请求示例

**登录：**
```json
POST /api/login
{ "username": "admin", "password": "123456" }

→ { "token": "eyJ...", "user": { "id": 1, "username": "admin" } }
```

**对话：**
```json
POST /api/chat
Authorization: Bearer eyJ...
{
  "message": "你好，请介绍一下自己",
  "session_id": null,
  "model": "deepseek-chat"
}

→ {
  "session_id": 1,
  "message": { "role": "assistant", "content": "你好！我是..." },
  "intent": "greeting",
  "confidence": 0.95,
  "model": "deepseek-chat"
}
```

---

## 🧠 意图识别

基于 `sklearn` 的 `TfidfVectorizer` + `LogisticRegression`，支持 **8 类意图**：

| 类别 | 触发词示例 |
|------|-----------|
| `greeting` | 你好、嗨、早上好 |
| `farewell` | 再见、拜拜、晚安 |
| `thanks` | 谢谢、感谢、多谢 |
| `help` | 帮助、怎么用、有什么功能 |
| `weather` | 天气、温度、会下雨吗 |
| `news` | 新闻、头条、最新消息 |
| `question` | 什么是、为什么、怎么做 |
| `general` | 讲个笑话、随便聊聊 |

---

## 🎭 Mock 模式

当未配置任何 API Key 时，系统自动进入 **Mock 演示模式**，返回预设的友好回复。适合：

- 快速验证前后端联通
- 不依赖外部 API 的演示场景
- 前端开发调试

配置真实 API Key 后自动切换为真实大模型对话：

```env
# flask-api/.env
DEEPSEEK_API_KEY=sk-your-deepseek-key
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1
DEEPSEEK_MODEL=deepseek-chat

QWEN_API_KEY=sk-your-qwen-key
QWEN_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
QWEN_MODEL=qwen-plus

DEFAULT_LLM=deepseek
```

---

## 🛡️ 安全特性

- **JWT Token 鉴权**：7 天过期，所有接口需携带 Bearer Token
- **会话隔离**：用户只能访问自己的会话和消息
- **密码加密存储**：通过 User 模型的 `check_password` 校验
- **前端路由守卫**：`vue-router` beforeEach 拦截未登录访问
- **401 自动跳转**：Axios 响应拦截器自动回到登录页

---

## 📝 License

MIT
