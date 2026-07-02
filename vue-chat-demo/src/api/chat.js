import request from '../utils/request'

/**
 * 获取可用模型列表
 */
export function getModels() {
  return request.get('/api/models')
}

/**
 * 发送消息获取 AI 回复
 * @param {number|null} sessionId - 会话 ID，null 表示新建会话
 * @param {string} message - 用户消息
 * @param {string|null} model - 模型标识
 */
export function sendMessage(sessionId, message, model) {
  return request.post('/api/chat', {
    session_id: sessionId,
    message,
    model,
  })
}

/**
 * 获取用户会话列表
 */
export function getSessions() {
  return request.get('/api/sessions')
}

/**
 * 获取指定会话的消息历史
 * @param {number} sessionId
 */
export function getSessionMessages(sessionId) {
  return request.get(`/api/sessions/${sessionId}/messages`)
}
