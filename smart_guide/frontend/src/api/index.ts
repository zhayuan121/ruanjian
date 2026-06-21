/**
 * 前端API服务 - 灵境智游系统
 * 封装所有后端API调用
 */

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000/api'
const WS_BASE = import.meta.env.VITE_WS_BASE || 'ws://localhost:8000/ws'

// ==================== 通用工具 ====================

function getToken(): string | null {
  return localStorage.getItem('admin_token')
}

async function request(path: string, options: RequestInit = {}): Promise<any> {
  const token = getToken()
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...(options.headers as Record<string, string> || {})
  }

  if (token) {
    headers['Authorization'] = `Bearer ${token}`
  }

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers
  })

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: '请求失败' }))
    throw new Error(error.detail || `HTTP ${response.status}`)
  }

  return response.json()
}

// ==================== 游客端API ====================

export const touristApi = {
  /** 游客注册/登录 */
  register(data: { device_id: string; nickname?: string; interests?: string[]; latitude?: number; longitude?: number }) {
    return request('/tourist/register', { method: 'POST', body: JSON.stringify(data) })
  },

  /** 智能对话 */
  chat(data: { message: string; session_id?: string; tourist_id?: number; latitude?: number; longitude?: number }) {
    return request('/tourist/chat', { method: 'POST', body: JSON.stringify(data) })
  },

  /** 路线推荐 */
  recommendRoute(data: { tourist_id: number; interests: string[]; latitude?: number; longitude?: number }) {
    return request('/tourist/recommend-route', { method: 'POST', body: JSON.stringify(data) })
  },

  /** 提交反馈 */
  submitFeedback(data: { tourist_id: number; conversation_id: number; rating: number; content?: string }) {
    return request('/tourist/feedback', { method: 'POST', body: JSON.stringify(data) })
  },

  /** 获取对话历史 */
  getHistory(touristId: number) {
    return request(`/tourist/history/${touristId}`)
  },

  /** 获取景点列表 */
  getScenicSpots(params?: { category?: string; latitude?: number; longitude?: number }) {
    const query = new URLSearchParams()
    if (params?.category) query.set('category', params.category)
    if (params?.latitude) query.set('latitude', String(params.latitude))
    if (params?.longitude) query.set('longitude', String(params.longitude))
    const qs = query.toString()
    return request(`/tourist/scenic-spots${qs ? '?' + qs : ''}`)
  },

  /** 更新位置 */
  updateLocation(data: { tourist_id: number; latitude: number; longitude: number }) {
    return request('/tourist/location', { method: 'POST', body: JSON.stringify(data) })
  }
}

// ==================== 管理后台API ====================

export const adminApi = {
  /** 管理员登录 */
  login(username: string, password: string) {
    return request('/admin/login', {
      method: 'POST',
      body: JSON.stringify({ username, password })
    })
  },

  /** 获取数据大屏 */
  getDashboard() {
    return request('/admin/dashboard')
  },

  /** 获取游客洞察 */
  getTouristInsights(days: number = 7) {
    return request(`/admin/tourist-insights?days=${days}`)
  },

  /** 获取服务日志 */
  getServiceLogs(page: number = 1, size: number = 20) {
    return request(`/admin/service-logs?page=${page}&size=${size}`)
  },

  /** 获取游客列表 */
  getTourists(page: number = 1, size: number = 20) {
    return request(`/admin/tourists?page=${page}&size=${size}`)
  }
}

// ==================== 知识库API ====================

export const knowledgeApi = {
  /** 获取文档列表 */
  getDocuments(category?: string) {
    const query = category ? `?category=${category}` : ''
    return request(`/knowledge/documents${query}`)
  },

  /** 获取文档详情 */
  getDocumentDetail(id: number) {
    return request(`/knowledge/documents/${id}`)
  },

  /** 添加文档 */
  addDocument(data: { title: string; content: string; category?: string; tags?: string[]; source?: string }) {
    return request('/knowledge/documents', { method: 'POST', body: JSON.stringify(data) })
  },

  /** 上传文档文件 */
  uploadDocument(file: File, category: string = 'general') {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('category', category)
    const token = getToken()
    return fetch(`${API_BASE}/knowledge/documents/upload`, {
      method: 'POST',
      headers: token ? { 'Authorization': `Bearer ${token}` } : {},
      body: formData
    }).then(r => r.json())
  },

  /** 更新文档 */
  updateDocument(id: number, data: any) {
    return request(`/knowledge/documents/${id}`, { method: 'PUT', body: JSON.stringify(data) })
  },

  /** 删除文档 */
  deleteDocument(id: number) {
    return request(`/knowledge/documents/${id}`, { method: 'DELETE' })
  },

  /** 搜索知识库 */
  search(query: string, topK: number = 5) {
    return request('/knowledge/search', { method: 'POST', body: JSON.stringify({ query, top_k: topK }) })
  },

  /** 导入景区资料 */
  importScenicData() {
    return request('/knowledge/import', { method: 'POST' })
  },

  /** 查看导入状态 */
  getImportStatus() {
    return request('/knowledge/import/status')
  }
}

// ==================== 数字人API ====================

export const digitalHumanApi = {
  /** 获取当前配置 */
  getActiveConfig() {
    return request('/digital-human/config')
  },

  /** 获取所有配置 */
  getAllConfigs() {
    return request('/digital-human/configs')
  },

  /** 创建配置 */
  createConfig(data: any) {
    return request('/digital-human/config', { method: 'POST', body: JSON.stringify(data) })
  },

  /** 更新配置 */
  updateConfig(id: number, data: any) {
    return request(`/digital-human/config/${id}`, { method: 'PUT', body: JSON.stringify(data) })
  },

  /** 获取表情参数 */
  getExpression(emotion: string) {
    return request(`/digital-human/expressions/${emotion}`)
  },

  /** 生成口型同步 */
  generateLipSync(text: string) {
    return request('/digital-human/lip-sync', { method: 'POST', body: JSON.stringify({ text }) })
  },

  /** 生成手势 */
  generateGesture(emotion: string = 'neutral', actionType: string = 'speak') {
    return request('/digital-human/gesture', { method: 'POST', body: JSON.stringify({ emotion, action_type: actionType }) })
  }

}

// ==================== 语音API ====================

export const voiceApi = {
  /** 文本转语音 */
  textToSpeech(data: { text: string; voice_type?: string; speed?: string; pitch?: string }) {
    return request('/voice/tts', { method: 'POST', body: JSON.stringify(data) })
  },

  /** 获取可用语音 */
  getVoices() {
    return request('/voice/voices')
  }
}

// ==================== WebSocket ====================

export function createWebSocket(clientId: string): WebSocket {
  const ws = new WebSocket(`${WS_BASE}/chat/${clientId}`)

  ws.onopen = () => {
    console.log('WebSocket连接成功')
  }

  ws.onerror = (error) => {
    console.error('WebSocket错误:', error)
  }

  ws.onclose = () => {
    console.log('WebSocket连接关闭')
  }

  return ws
}

// ==================== 系统API ====================

export const systemApi = {
  /** 健康检查 */
  healthCheck() {
    return fetch(`${API_BASE.replace('/api', '')}/health`).then(r => r.json())
  },

  /** 系统信息 */
  getSystemInfo() {
    return fetch(`${API_BASE.replace('/api', '')}/system/info`).then(r => r.json())
  }
}
