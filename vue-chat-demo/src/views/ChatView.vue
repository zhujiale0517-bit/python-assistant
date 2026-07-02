<template>
  <div class="chat-layout">
    <!-- ========== 左侧边栏：会话列表 ========== -->
    <aside class="sidebar">
      <div class="sidebar-header">
        <h2>💬 对话记录</h2>
      </div>

      <button class="new-chat-btn" @click="newChat">
        ＋ 新建对话
      </button>

      <div class="session-list">
        <div
          v-for="s in sessions"
          :key="s.id"
          class="session-item"
          :class="{ active: s.id === activeSessionId }"
          @click="selectSession(s)"
        >
          <div class="session-title">{{ s.title }}</div>
          <div class="session-time">{{ formatDate(s.updated_at) }}</div>
          <div class="session-count">{{ s.message_count }} 条消息</div>
        </div>

        <div v-if="sessions.length === 0" class="no-sessions">
          暂无对话记录
        </div>
      </div>

      <div class="sidebar-footer">
        <span class="user-info">👤 {{ user?.username || '' }}</span>
        <button class="logout-btn" @click="logout">退出登录</button>
      </div>
    </aside>

    <!-- ========== 右侧：聊天区域 ========== -->
    <main class="chat-main">
      <!-- 顶部栏 -->
      <header class="chat-header">
        <h1>🤖 多功能智能助手</h1>
        <div class="header-actions">
          <select v-model="selectedModel" class="model-select">
            <option v-for="m in models" :key="m.id" :value="m.id">
              {{ m.name }}
            </option>
          </select>
        </div>
      </header>

      <!-- 消息列表 -->
      <div class="message-area" ref="messageArea">
        <div v-if="messages.length === 0 && !isLoading" class="empty-hint">
          <div class="empty-icon">✨</div>
          <p>开始一段新的对话吧</p>
          <p class="sub">你可以问我任何问题，我会尽力帮助你</p>
        </div>

        <ChatBubble
          v-for="msg in messages"
          :key="msg._key || msg.id"
          :message="msg"
        />

        <div v-if="isLoading" class="typing-indicator">
          <span></span><span></span><span></span>
        </div>
      </div>

      <!-- 输入区域 -->
      <div class="input-area">
        <textarea
          ref="inputRef"
          v-model="inputMessage"
          class="msg-input"
          placeholder="输入消息，Enter 发送，Shift+Enter 换行"
          rows="1"
          :disabled="isLoading"
          @keydown="handleKeydown"
          @input="autoResize"
        ></textarea>
        <button
          class="send-btn"
          :disabled="!inputMessage.trim() || isLoading"
          @click="sendMessage"
        >
          发送
        </button>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, nextTick, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import ChatBubble from '../components/ChatBubble.vue'
import { getModels, sendMessage as apiSend, getSessions, getSessionMessages } from '../api/chat'

const router = useRouter()

// ---- 状态 ----
const models = ref([])
const selectedModel = ref('deepseek-chat')
const sessions = ref([])
const messages = ref([])
const activeSessionId = ref(null)
const inputMessage = ref('')
const isLoading = ref(false)
const messageArea = ref(null)
const inputRef = ref(null)

const user = JSON.parse(localStorage.getItem('user') || 'null')

// ---- 初始化 ----
onMounted(async () => {
  try {
    const [modelList, sessionList] = await Promise.all([
      getModels(),
      getSessions(),
    ])
    models.value = modelList
    if (modelList.length > 0) {
      selectedModel.value = modelList[0].id
    }
    sessions.value = sessionList
  } catch (err) {
    console.error('初始化失败:', err)
  }
})

// ---- 方法 ----
function newChat() {
  activeSessionId.value = null
  messages.value = []
  nextTick(() => inputRef.value?.focus())
}

async function selectSession(session) {
  activeSessionId.value = session.id
  isLoading.value = true
  try {
    const res = await getSessionMessages(session.id)
    messages.value = (res.messages || []).map((m, i) => ({ ...m, _key: `${m.id || i}` }))
  } catch (err) {
    console.error('加载消息失败:', err)
    messages.value = []
  } finally {
    isLoading.value = false
    scrollToBottom()
  }
}

async function sendMessage() {
  const text = inputMessage.value.trim()
  if (!text || isLoading.value) return

  const userMsg = {
    _key: `user-${Date.now()}`,
    role: 'user',
    content: text,
    created_at: new Date().toISOString(),
  }

  messages.value.push(userMsg)
  inputMessage.value = ''
  autoResize()
  isLoading.value = true
  scrollToBottom()

  try {
    const res = await apiSend(activeSessionId.value, text, selectedModel.value)

    const assistantMsg = {
      _key: `assistant-${Date.now()}`,
      role: 'assistant',
      content: res.message.content,
      model: res.model,
      intent: res.intent,
      created_at: new Date().toISOString(),
    }

    messages.value.push(assistantMsg)

    // 新建会话时更新 session_id
    if (!activeSessionId.value) {
      activeSessionId.value = res.session_id
    }

    // 刷新会话列表
    const sessionList = await getSessions()
    sessions.value = sessionList

    // 更新当前会话标题
    const current = sessions.value.find(s => s.id === activeSessionId.value)
    if (current) {
      current.title = current.title || text.slice(0, 20)
    }
  } catch (err) {
    const errMsg = {
      _key: `error-${Date.now()}`,
      role: 'assistant',
      content: `❌ 错误：${err.response?.data?.error || err.message || '请求失败'}`,
      created_at: new Date().toISOString(),
    }
    messages.value.push(errMsg)
  } finally {
    isLoading.value = false
    scrollToBottom()
  }
}

function handleKeydown(e) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    sendMessage()
  }
}

function autoResize() {
  const el = inputRef.value
  if (!el) return
  el.style.height = 'auto'
  el.style.height = Math.min(el.scrollHeight, 120) + 'px'
}

function scrollToBottom() {
  nextTick(() => {
    const el = messageArea.value
    if (el) {
      el.scrollTop = el.scrollHeight
    }
  })
}

function formatDate(iso) {
  if (!iso) return ''
  const d = new Date(iso)
  const now = new Date()
  const diff = now - d
  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return `${Math.floor(diff / 60000)} 分钟前`
  if (diff < 86400000) return `${Math.floor(diff / 3600000)} 小时前`
  return `${d.getMonth() + 1}/${d.getDate()} ${d.getHours()}:${String(d.getMinutes()).padStart(2, '0')}`
}

function logout() {
  localStorage.removeItem('token')
  localStorage.removeItem('user')
  router.push('/login')
}
</script>

<style scoped>
.chat-layout {
  display: flex;
  height: 100vh;
}

/* ---- 侧边栏 ---- */
.sidebar {
  width: 260px;
  min-width: 260px;
  background: #2c2f3e;
  color: #ccc;
  display: flex;
  flex-direction: column;
}

.sidebar-header {
  padding: 20px 16px 12px;
}

.sidebar-header h2 {
  font-size: 16px;
  font-weight: 600;
  color: #fff;
}

.new-chat-btn {
  margin: 8px 12px;
  padding: 10px 0;
  border: 1px dashed #555;
  border-radius: 8px;
  background: transparent;
  color: #aaa;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.2s;
}

.new-chat-btn:hover {
  border-color: #667eea;
  color: #667eea;
}

.session-list {
  flex: 1;
  overflow-y: auto;
  padding: 4px 8px;
}

.session-item {
  padding: 12px 12px;
  margin: 2px 0;
  border-radius: 8px;
  cursor: pointer;
  transition: background 0.15s;
}

.session-item:hover {
  background: rgba(255, 255, 255, 0.08);
}

.session-item.active {
  background: rgba(102, 126, 234, 0.25);
}

.session-title {
  font-size: 14px;
  color: #eee;
  margin-bottom: 4px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.session-time {
  font-size: 11px;
  color: #888;
}

.session-count {
  font-size: 11px;
  color: #777;
}

.no-sessions {
  text-align: center;
  padding: 40px 16px;
  color: #666;
  font-size: 13px;
}

.sidebar-footer {
  padding: 12px 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.user-info {
  font-size: 13px;
  color: #aaa;
}

.logout-btn {
  padding: 6px 12px;
  border: none;
  border-radius: 6px;
  background: rgba(255, 255, 255, 0.1);
  color: #ccc;
  font-size: 12px;
  cursor: pointer;
}

.logout-btn:hover {
  background: rgba(231, 76, 60, 0.3);
}

/* ---- 主聊天区 ---- */
.chat-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: #f0f2f5;
}

.chat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 24px;
  background: #fff;
  border-bottom: 1px solid #e8e8e8;
}

.chat-header h1 {
  font-size: 18px;
  color: #333;
}

.model-select {
  padding: 6px 12px;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 14px;
  outline: none;
  cursor: pointer;
}

.message-area {
  flex: 1;
  overflow-y: auto;
  padding: 20px 0;
}

.empty-hint {
  text-align: center;
  margin-top: 120px;
  color: #bbb;
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.empty-hint p {
  font-size: 16px;
  margin-bottom: 4px;
}

.empty-hint .sub {
  font-size: 13px;
  color: #ccc;
}

/* 打字指示器 */
.typing-indicator {
  display: flex;
  gap: 5px;
  padding: 12px 32px;
}

.typing-indicator span {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #ccc;
  animation: blink 1.4s infinite;
}

.typing-indicator span:nth-child(2) { animation-delay: 0.2s; }
.typing-indicator span:nth-child(3) { animation-delay: 0.4s; }

@keyframes blink {
  0%, 60%, 100% { opacity: 0.3; }
  30% { opacity: 1; }
}

/* ---- 输入区域 ---- */
.input-area {
  display: flex;
  align-items: flex-end;
  gap: 12px;
  padding: 16px 24px;
  background: #fff;
  border-top: 1px solid #e8e8e8;
}

.msg-input {
  flex: 1;
  padding: 10px 14px;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  font-size: 15px;
  outline: none;
  resize: none;
  line-height: 1.5;
  font-family: inherit;
  max-height: 120px;
}

.msg-input:focus {
  border-color: #667eea;
}

.send-btn {
  width: 72px;
  height: 40px;
  border: none;
  border-radius: 8px;
  background: #667eea;
  color: #fff;
  font-size: 15px;
  cursor: pointer;
  transition: background 0.2s;
  flex-shrink: 0;
}

.send-btn:hover:not(:disabled) {
  background: #5a6fd6;
}

.send-btn:disabled {
  background: #ccc;
  cursor: not-allowed;
}
</style>
