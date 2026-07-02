import request from '../utils/request'

/**
 * 用户登录
 * @param {string} username
 * @param {string} password
 * @returns {Promise<{token: string, user: object}>}
 */
export function login(username, password) {
  return request.post('/api/login', { username, password })
}
