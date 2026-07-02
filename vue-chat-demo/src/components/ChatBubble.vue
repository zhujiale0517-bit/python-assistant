<template>
  <div class="chat-bubble" :class="[message.role]">
    <div class="bubble-content">
      <div class="bubble-text">{{ message.content }}</div>
      <div class="bubble-meta">
        <span v-if="message.role === 'assistant' && message.model" class="model-tag">
          {{ message.model }}
        </span>
        <span v-if="message.role === 'assistant' && message.intent" class="intent-tag">
          {{ message.intent }}
        </span>
        <span class="timestamp">{{ formatTime(message.created_at) }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  message: {
    type: Object,
    required: true,
    // { role, content, model?, intent?, created_at? }
  },
})

function formatTime(iso) {
  if (!iso) return ''
  const d = new Date(iso)
  const pad = (n) => String(n).padStart(2, '0')
  return `${pad(d.getHours())}:${pad(d.getMinutes())}`
}
</script>

<style scoped>
.chat-bubble {
  display: flex;
  margin-bottom: 16px;
  padding: 0 16px;
}

.chat-bubble.user {
  justify-content: flex-end;
}

.chat-bubble.assistant {
  justify-content: flex-start;
}

.bubble-content {
  max-width: 75%;
  padding: 12px 16px;
  border-radius: 12px;
  position: relative;
}

.chat-bubble.user .bubble-content {
  background: #667eea;
  color: #fff;
  border-bottom-right-radius: 4px;
}

.chat-bubble.assistant .bubble-content {
  background: #fff;
  color: #333;
  border-bottom-left-radius: 4px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.06);
}

.bubble-text {
  font-size: 15px;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-word;
}

.bubble-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 6px;
  font-size: 11px;
  opacity: 0.7;
}

.model-tag {
  background: rgba(0, 0, 0, 0.08);
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 10px;
}

.intent-tag {
  background: rgba(0, 0, 0, 0.05);
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 10px;
}

.chat-bubble.user .model-tag,
.chat-bubble.user .intent-tag {
  background: rgba(255, 255, 255, 0.2);
}
</style>
