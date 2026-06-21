<template>
  <div class="tourist-view">
    <!-- 顶部导航 -->
    <header class="header">
      <div class="header-content">
        <div class="logo">
          <el-icon :size="28" color="#409EFF"><Guide /></el-icon>
          <span class="logo-text">灵境智游</span>
        </div>
        <div class="header-actions">
          <el-button text @click="showRouteDialog = true">
            <el-icon><MapLocation /></el-icon> 路线推荐
          </el-button>
          <el-button text @click="showScenicDialog = true">
            <el-icon><Collection /></el-icon> 景点列表
          </el-button>
          <el-button text type="warning" @click="goToAdmin">
            <el-icon><Setting /></el-icon> 管理后台
          </el-button>
        </div>
      </div>
    </header>

    <div class="main-content">
      <!-- 数字人区域 -->
      <div class="digital-human-section">
        <div class="digital-human-container">
          <!-- Canvas 2D 数字人引擎（主显示，支持口型同步） -->
          <div class="avatar-area">
            <div class="avatar-wrapper" :class="{ speaking: isSpeaking }">
              <div id="live2d-container" ref="live2dContainer" class="live2d-canvas">
                <canvas ref="dhCanvas" class="dh-canvas" width="280" height="340"></canvas>
              </div>
              <div class="emotion-badge" v-if="currentEmotion">
                <el-tag :type="emotionTagType" size="small" effect="dark">
                  {{ emotionLabel }}
                </el-tag>
              </div>
            </div>
            <div class="guide-info">
              <h3>{{ digitalHumanName }}</h3>
              <p class="guide-title">AI智能导游</p>
            </div>
            <div class="voice-status" v-if="isSpeaking">
              <div class="voice-wave">
                <span v-for="i in 5" :key="i" class="wave-bar" :style="{ animationDelay: i * 0.1 + 's' }"></span>
              </div>
              <span class="voice-text">正在语音回复...</span>
            </div>
          </div>

          <!-- 快捷问题 -->
          <div class="quick-questions">
            <el-tag
              v-for="q in quickQuestions"
              :key="q"
              class="quick-tag"
              :class="{ active: currentQuestion === q }"
              @click="sendQuickQuestion(q)"
            >
              {{ q }}
            </el-tag>
          </div>
        </div>
      </div>

      <!-- 对话区域 -->
      <div class="chat-section">
        <div class="chat-header">
          <span class="chat-title">对话</span>
          <div class="header-right">
            <el-tag v-if="wsConnected" type="success" size="small" effect="dark">实时连接</el-tag>
            <el-tag v-else type="danger" size="small" effect="dark">离线</el-tag>
            <el-button text size="small" @click="clearChat">
              <el-icon><Delete /></el-icon> 清空对话
            </el-button>
          </div>
        </div>

        <div class="chat-messages" ref="messageContainer">
          <div v-if="messages.length === 0" class="chat-empty">
            <el-icon :size="48" color="#c0c4cc"><ChatLineSquare /></el-icon>
            <p>您好！我是小灵，您的智能导游</p>
            <p class="empty-hint">请问有什么可以帮助您的吗？</p>
          </div>

          <div
            v-for="(msg, index) in messages"
            :key="index"
            class="message-item"
            :class="msg.role"
          >
            <div class="message-avatar">
              <el-avatar :size="36" v-if="msg.role === 'assistant'">
                <el-icon><UserFilled /></el-icon>
              </el-avatar>
              <el-avatar :size="36" v-else>
                <el-icon><User /></el-icon>
              </el-avatar>
            </div>
            <div class="message-content">
              <div class="message-bubble" v-html="msg.content"></div>
              <div class="message-meta">
                <span class="message-time">{{ msg.time }}</span>
                <el-button v-if="msg.role === 'assistant'" text size="small" @click="speakText(msg.content)" title="语音播放">
                  <el-icon><Microphone /></el-icon>
                </el-button>
              </div>
            </div>
          </div>

          <!-- 加载中 -->
          <div v-if="isLoading" class="message-item assistant">
            <div class="message-avatar">
              <el-avatar :size="36">
                <el-icon><UserFilled /></el-icon>
              </el-avatar>
            </div>
            <div class="message-content">
              <div class="message-bubble loading">
                <span class="dot">.</span><span class="dot">.</span><span class="dot">.</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 输入区域 -->
        <div class="chat-input">
          <div class="input-wrapper">
            <el-input
              v-model="inputMessage"
              type="textarea"
              :rows="2"
              placeholder="输入您的问题..."
              @keyup.enter="sendMessage"
              :disabled="isLoading"
            />
          </div>
          <div class="input-actions">
            <el-button
              :type="isListening ? 'danger' : 'primary'"
              :icon="Microphone"
              circle
              @click="startVoiceInput"
              :disabled="isLoading"
              :title="isListening ? '点击停止录音' : '语音输入'"
            />
            <el-button
              type="primary"
              @click="sendMessage"
              :disabled="!inputMessage.trim() || isLoading"
            >
              发送
            </el-button>
          </div>
        </div>
      </div>
    </div>

    <!-- 路线推荐对话框 -->
    <el-dialog v-model="showRouteDialog" title="个性化路线推荐" width="600px">
      <div class="route-dialog">
        <p class="dialog-desc">请选择您的兴趣，为您推荐最佳游览路线：</p>
        <el-checkbox-group v-model="selectedInterests" class="interest-group">
          <el-checkbox v-for="interest in interests" :key="interest" :value="interest">
            {{ interest }}
          </el-checkbox>
        </el-checkbox-group>
        <el-button type="primary" @click="getRouteRecommendation" class="recommend-btn">
          获取推荐路线
        </el-button>
        <div v-if="recommendedRoutes.length > 0" class="route-results">
          <h4>推荐路线</h4>
          <el-card v-for="route in recommendedRoutes" :key="route.id" class="route-card">
            <div class="route-header">
              <h5>{{ route.name }}</h5>
              <el-tag size="small">{{ route.duration }}</el-tag>
            </div>
            <p class="route-desc">{{ route.description }}</p>
            <div class="route-spots">
              <el-tag v-for="spot in route.spots" :key="spot.id" size="small" type="info">
                {{ spot.name }}
              </el-tag>
            </div>
          </el-card>
        </div>
      </div>
    </el-dialog>

    <!-- 景点列表对话框 -->
    <el-dialog v-model="showScenicDialog" title="景区景点" width="700px">
      <div class="scenic-list">
        <el-table :data="scenicSpots" style="width: 100%" stripe>
          <el-table-column prop="name" label="景点名称" width="150" />
          <el-table-column prop="description" label="简介" min-width="250" show-overflow-tooltip />
          <el-table-column prop="category" label="类型" width="100" />
          <el-table-column prop="opening_hours" label="开放时间" width="150" />
        </el-table>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { Microphone } from '@element-plus/icons-vue'
import { touristApi, digitalHumanApi } from '@/api'

// ==================== 状态 ====================
const inputMessage = ref('')
const messages = ref<Array<{ role: string; content: string; time: string }>>([])
const isLoading = ref(false)
const isSpeaking = ref(false)
const currentEmotion = ref('neutral')
const currentQuestion = ref('')
const messageContainer = ref<HTMLElement | null>(null)
const showRouteDialog = ref(false)
const showScenicDialog = ref(false)
const selectedInterests = ref<string[]>([])
const recommendedRoutes = ref<any[]>([])
const scenicSpots = ref<any[]>([])
const digitalHumanName = ref('小灵')

// 数字人配置（从后端加载）
const dhConfig = ref({
  hair_style: 'long',
  hair_color: '#4a3728',
  eye_color: '#333333',
  skin_tone: '#ffe0bd',
  costume: 'modern',
  costume_color: '#5a6fd6',
  accessory: 'none',
  background_style: 'gradient',
  voice_speed: 1.0,
  voice_pitch: 1.1,
  greeting: '您好！欢迎来到景区，我是您的智能导游，很高兴为您服务！',
  personality: '热情、专业、耐心',
})


const interests = ['历史文化', '自然风光', '美食体验', '亲子游玩', '休闲度假']

const quickQuestions = [
  '你好！请介绍一下景区',
  '有什么推荐的游览路线？',
  '这里有什么历史文化故事？',
  '景区有哪些特色美食？',
  '附近有什么好玩的景点？'
]

// ==================== WebSocket ====================
const wsConnected = ref(false)
let ws: WebSocket | null = null
const sessionId = 'session_' + Date.now()

const connectWebSocket = () => {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  // 使用后端 WebSocket 地址（从环境变量读取，默认 localhost:8000）
  const wsHost = import.meta.env.VITE_WS_BASE || 'ws://localhost:8000/ws'
  const wsUrl = `${wsHost}/chat/${sessionId}`
  try {
    ws = new WebSocket(wsUrl)
    ws.onopen = () => { wsConnected.value = true; console.log('WebSocket 连接成功') }
    ws.onmessage = (event) => { handleWsMessage(JSON.parse(event.data)) }
    ws.onclose = () => { wsConnected.value = false; setTimeout(connectWebSocket, 5000) }
    ws.onerror = () => { wsConnected.value = false }
  } catch (e) { wsConnected.value = false }
}

const handleWsMessage = (data: any) => {
  if (data.type === 'reply') {
    messages.value.push({ role: 'assistant', content: data.content, time: new Date().toLocaleTimeString() })
    currentEmotion.value = data.emotion || 'neutral'
    speakText(data.content)
    isLoading.value = false
    scrollToBottom()
  }
}

const sendWsMessage = (text: string) => {
  if (ws && ws.readyState === WebSocket.OPEN) {
    ws.send(JSON.stringify({ type: 'chat', content: text }))
    return true
  }
  return false
}


// ==================== Canvas 2D 数字人引擎（主显示，支持口型同步） ====================
const live2dContainer = ref<HTMLElement | null>(null)
const dhCanvas = ref<HTMLCanvasElement | null>(null)
let dhCtx: CanvasRenderingContext2D | null = null
let dhAnimFrame: number = 0
let dhTime = 0
let blinkTimer = 0
let isBlinking = false

const initDigitalHuman = () => {
  const canvas = dhCanvas.value
  if (!canvas) return
  const ctx = canvas.getContext('2d')
  if (!ctx) return
  dhCtx = ctx
  animateDigitalHuman()
}

const drawDigitalHuman = () => {
  if (!dhCtx || !dhCanvas.value) return
  const ctx = dhCtx
  const w = 280, h = 340
  const emotion = currentEmotion.value
  const speaking = isSpeaking.value
  const mouthRatio = mouthOpenRatio.value
  const cfg = dhConfig.value

  ctx.clearRect(0, 0, w, h)

  // === 背景 ===
  if (cfg.background_style === 'gradient') {
    const grad = ctx.createLinearGradient(0, 0, w, h)
    grad.addColorStop(0, '#667eea')
    grad.addColorStop(1, '#764ba2')
    ctx.fillStyle = grad
    ctx.fillRect(0, 0, w, h)
  } else if (cfg.background_style === 'solid') {
    ctx.fillStyle = '#f0f2f5'
    ctx.fillRect(0, 0, w, h)
  } else if (cfg.background_style === 'scenic') {
    const grad = ctx.createLinearGradient(0, 0, 0, h)
    grad.addColorStop(0, '#87CEEB')
    grad.addColorStop(0.6, '#90EE90')
    ctx.fillStyle = grad
    ctx.fillRect(0, 0, w, h)
    ctx.fillStyle = '#228B22'
    ctx.beginPath()
    ctx.moveTo(0, 200)
    ctx.lineTo(80, 100)
    ctx.lineTo(160, 200)
    ctx.fill()
    ctx.beginPath()
    ctx.moveTo(120, 200)
    ctx.lineTo(200, 80)
    ctx.lineTo(280, 200)
    ctx.fill()
  }

  // === 身体/服装 ===
  const costumeColors: Record<string, string> = {
    modern: cfg.costume_color,
    hanfu: '#e74c3c',
    ethnic: '#9b59b6',
    professional: '#2c3e50',
    casual: '#3498db',
  }
  const costumeColor = costumeColors[cfg.costume] || cfg.costume_color

  ctx.fillStyle = costumeColor
  ctx.beginPath()
  ctx.ellipse(140, 240, 55, 35, 0, 0, Math.PI * 2)
  ctx.fill()

  // 衣领 - 根据服装风格
  if (cfg.costume === 'hanfu') {
    ctx.fillStyle = '#c0392b'
    ctx.beginPath()
    ctx.moveTo(120, 220)
    ctx.lineTo(140, 250)
    ctx.lineTo(160, 220)
    ctx.closePath()
    ctx.fill()
    ctx.fillStyle = '#e74c3c'
    ctx.beginPath()
    ctx.moveTo(140, 220)
    ctx.lineTo(160, 245)
    ctx.lineTo(170, 220)
    ctx.closePath()
    ctx.fill()
  } else if (cfg.costume === 'ethnic') {
    ctx.strokeStyle = '#f1c40f'
    ctx.lineWidth = 3
    ctx.beginPath()
    ctx.ellipse(140, 240, 50, 32, 0, 0, Math.PI * 2)
    ctx.stroke()
    ctx.fillStyle = '#f1c40f'
    ctx.beginPath()
    ctx.arc(140, 228, 4, 0, Math.PI * 2)
    ctx.fill()
  } else {
    ctx.fillStyle = '#4a5fc6'
    ctx.beginPath()
    ctx.moveTo(120, 220)
    ctx.lineTo(140, 250)
    ctx.lineTo(160, 220)
    ctx.closePath()
    ctx.fill()
  }

  // === 头部 ===
  ctx.fillStyle = cfg.skin_tone
  ctx.beginPath()
  ctx.arc(140, 145, 85, 0, Math.PI * 2)
  ctx.fill()

  // === 头发 ===
  ctx.fillStyle = cfg.hair_color

  if (cfg.hair_style === 'long') {
    ctx.beginPath()
    ctx.arc(140, 130, 80, Math.PI, 0)
    ctx.fill()
    ctx.beginPath()
    ctx.ellipse(68, 155, 18, 65, 0.2, 0, Math.PI * 2)
    ctx.fill()
    ctx.beginPath()
    ctx.ellipse(212, 155, 18, 65, -0.2, 0, Math.PI * 2)
    ctx.fill()
    ctx.beginPath()
    ctx.ellipse(140, 98, 55, 22, 0, Math.PI, 0)
    ctx.fill()
  } else if (cfg.hair_style === 'short') {
    ctx.beginPath()
    ctx.arc(140, 128, 78, Math.PI, 0)
    ctx.fill()
    ctx.beginPath()
    ctx.ellipse(140, 100, 50, 18, 0, Math.PI, 0)
    ctx.fill()
  } else if (cfg.hair_style === 'ponytail') {
    ctx.beginPath()
    ctx.arc(140, 130, 78, Math.PI, 0)
    ctx.fill()
    ctx.beginPath()
    ctx.ellipse(140, 98, 55, 20, 0, Math.PI, 0)
    ctx.fill()
    ctx.beginPath()
    ctx.ellipse(200, 170, 15, 50, -0.5, 0, Math.PI * 2)
    ctx.fill()
  } else if (cfg.hair_style === 'bun') {
    ctx.beginPath()
    ctx.arc(140, 132, 78, Math.PI, 0)
    ctx.fill()
    ctx.beginPath()
    ctx.ellipse(140, 98, 55, 18, 0, Math.PI, 0)
    ctx.fill()
    ctx.beginPath()
    ctx.arc(140, 72, 25, 0, Math.PI * 2)
    ctx.fill()
  } else if (cfg.hair_style === 'braid') {
    ctx.beginPath()
    ctx.arc(140, 130, 78, Math.PI, 0)
    ctx.fill()
    ctx.beginPath()
    ctx.ellipse(140, 98, 55, 20, 0, Math.PI, 0)
    ctx.fill()
    ctx.beginPath()
    ctx.ellipse(75, 170, 12, 40, 0.3, 0, Math.PI * 2)
    ctx.fill()
    ctx.beginPath()
    ctx.ellipse(205, 170, 12, 40, -0.3, 0, Math.PI * 2)
    ctx.fill()
  }

  // === 配饰 ===
  if (cfg.accessory === 'glasses') {
    ctx.strokeStyle = '#333'
    ctx.lineWidth = 2
    ctx.strokeRect(100, 118, 35, 22)
    ctx.strokeRect(145, 118, 35, 22)
    ctx.beginPath()
    ctx.moveTo(135, 128)
    ctx.lineTo(145, 128)
    ctx.stroke()
  } else if (cfg.accessory === 'hat') {
    ctx.fillStyle = cfg.costume_color
    ctx.beginPath()
    ctx.ellipse(140, 80, 60, 15, 0, 0, Math.PI * 2)
    ctx.fill()
    ctx.beginPath()
    ctx.ellipse(140, 75, 40, 30, 0, Math.PI, 0)
    ctx.fill()
  } else if (cfg.accessory === 'flower') {
    const colors = ['#ff6b6b', '#ffa502', '#ff6b6b', '#ffa502', '#ff6b6b']
    for (let i = 0; i < 5; i++) {
      const angle = (i / 5) * Math.PI * 2 - Math.PI / 2
      ctx.fillStyle = colors[i]
      ctx.beginPath()
      ctx.arc(190 + Math.cos(angle) * 8, 90 + Math.sin(angle) * 8, 6, 0, Math.PI * 2)
      ctx.fill()
    }
    ctx.fillStyle = '#ffd700'
    ctx.beginPath()
    ctx.arc(190, 90, 4, 0, Math.PI * 2)
    ctx.fill()
  } else if (cfg.accessory === 'earring') {
    ctx.fillStyle = '#ffd700'
    ctx.beginPath()
    ctx.arc(68, 175, 4, 0, Math.PI * 2)
    ctx.fill()
    ctx.beginPath()
    ctx.arc(212, 175, 4, 0, Math.PI * 2)
    ctx.fill()
  }

  // === 眉毛 ===
  ctx.strokeStyle = '#8B4513'
  ctx.lineWidth = 3
  ctx.lineCap = 'round'
  let browYOffset = 0
  if (emotion === 'surprised') browYOffset = -5
  else if (emotion === 'concerned') browYOffset = 3
  else if (emotion === 'thinking') browYOffset = 2

  ctx.beginPath()
  ctx.moveTo(108, 108 + browYOffset)
  ctx.lineTo(130, 106 + browYOffset)
  ctx.stroke()
  ctx.beginPath()
  ctx.moveTo(150, 106 + browYOffset)
  ctx.lineTo(172, 108 + browYOffset)
  ctx.stroke()

  // === 眼睛 ===
  let eyeScaleY = 1
  if (isBlinking) eyeScaleY = 0.1
  else if (emotion === 'happy') eyeScaleY = 0.6
  else if (emotion === 'surprised') eyeScaleY = 1.3

  ctx.fillStyle = cfg.eye_color
  ;[115, 165].forEach(x => {
    ctx.save()
    ctx.translate(x, 128)
    ctx.scale(1, eyeScaleY)
    ctx.beginPath()
    ctx.arc(0, 0, 13, 0, Math.PI * 2)
    ctx.fill()
    ctx.restore()
  })

  // 瞳孔高光
  if (eyeScaleY > 0.3) {
    ctx.fillStyle = '#fff'
    ctx.beginPath()
    ctx.arc(118, 125, 5, 0, Math.PI * 2)
    ctx.fill()
    ctx.beginPath()
    ctx.arc(168, 125, 5, 0, Math.PI * 2)
    ctx.fill()
  }

  // === 腮红 ===
  if (emotion === 'happy' || emotion === 'excited') {
    ctx.fillStyle = 'rgba(255, 150, 150, 0.3)'
    ctx.beginPath()
    ctx.ellipse(95, 145, 10, 6, 0, 0, Math.PI * 2)
    ctx.fill()
    ctx.beginPath()
    ctx.ellipse(185, 145, 10, 6, 0, 0, Math.PI * 2)
    ctx.fill()
  }

  // === 鼻子 ===
  ctx.fillStyle = '#f0b88a'
  ctx.beginPath()
  ctx.ellipse(140, 155, 5, 6, 0, 0, Math.PI * 2)
  ctx.fill()

  // === 嘴巴（支持口型同步） ===
  if (speaking) {
    const mh = Math.max(4, mouthRatio * 20)
    const mw = 12 + mouthRatio * 16
    ctx.fillStyle = '#e88'
    ctx.beginPath()
    ctx.ellipse(140, 178, mw / 2, mh / 2, 0, 0, Math.PI * 2)
    ctx.fill()
    if (mouthRatio > 0.5) {
      ctx.fillStyle = '#c66'
      ctx.beginPath()
      ctx.ellipse(140, 178, mw / 3, mh / 3, 0, 0, Math.PI * 2)
      ctx.fill()
    }
  } else if (emotion === 'happy') {
    ctx.beginPath()
    ctx.arc(140, 175, 12, 0.1, Math.PI - 0.1)
    ctx.strokeStyle = '#e88'
    ctx.lineWidth = 3
    ctx.stroke()
  } else if (emotion === 'surprised') {
    ctx.fillStyle = '#e88'
    ctx.beginPath()
    ctx.ellipse(140, 178, 10, 12, 0, 0, Math.PI * 2)
    ctx.fill()
  } else {
    ctx.beginPath()
    ctx.arc(140, 176, 8, 0.2, Math.PI - 0.2)
    ctx.strokeStyle = '#e88'
    ctx.lineWidth = 2.5
    ctx.stroke()
  }
}


const animateDigitalHuman = () => {
  dhTime += 0.016
  blinkTimer += 0.016
  if (blinkTimer > 3 + Math.random() * 2 && !isBlinking) {
    isBlinking = true
    setTimeout(() => { isBlinking = false }, 150)
    blinkTimer = 0
  }
  drawDigitalHuman()
  dhAnimFrame = requestAnimationFrame(animateDigitalHuman)
}

// ==================== TTS 语音合成 ====================
let currentUtterance: SpeechSynthesisUtterance | null = null
let lipSyncTimer: any = null

const speakText = (text: string) => {
  if (!window.speechSynthesis) return
  window.speechSynthesis.cancel()
  stopLipSync()

  const cleanText = text.replace(/<[^>]*>/g, '')
  if (!cleanText.trim()) return

  const utterance = new SpeechSynthesisUtterance(cleanText)
  utterance.lang = 'zh-CN'
  // 使用后端配置的语速和音调
  utterance.rate = dhConfig.value.voice_speed || 1.0
  utterance.pitch = dhConfig.value.voice_pitch || 1.1
  utterance.volume = 1.0

  const voices = window.speechSynthesis.getVoices()
  const zhVoice = voices.find(v => v.lang.includes('zh'))
  if (zhVoice) utterance.voice = zhVoice

  utterance.onstart = () => {
    isSpeaking.value = true
    currentUtterance = utterance
    startLipSyncAuto(cleanText)
  }

  utterance.onend = () => {
    isSpeaking.value = false
    currentUtterance = null
    stopLipSync()
  }

  utterance.onerror = () => {
    isSpeaking.value = false
    currentUtterance = null
    stopLipSync()
  }

  currentUtterance = utterance
  window.speechSynthesis.speak(utterance)
}


const stopSpeaking = () => {
  if (window.speechSynthesis) window.speechSynthesis.cancel()
  currentUtterance = null
  isSpeaking.value = false
  stopLipSync()
}

// ==================== 口型同步动画（改进版 - 更自然的说话效果） ====================
const lipSyncActive = ref(false)
let lipAnimFrame: any = null
const mouthOpenRatio = ref(0.2)

const startLipSyncAuto = (text: string) => {
  lipSyncActive.value = true
  let frame = 0
  
  // 基于文本内容生成口型节奏
  // 分析文本中的元音和辅音分布，产生更自然的说话节奏
  const cleanText = text.replace(/[^a-zA-Z\u4e00-\u9fa5]/g, '')
  
  // 预计算每个字符的口型开合度
  const mouthPatterns: number[] = []
  for (const char of cleanText) {
    // 中文元音（啊、哦、喔等）开合度大
    if (/[啊阿呀哇哦喔噢哟呀耶耶耶]/.test(char)) {
      mouthPatterns.push(0.85)
    }
    // 中文圆唇音
    else if (/[喔哦噢嚄呜乌无五物]/.test(char)) {
      mouthPatterns.push(0.65)
    }
    // 中文窄唇音
    else if (/[衣一以意咦]/.test(char)) {
      mouthPatterns.push(0.35)
    }
    // 英文元音
    else if (/[aeiouAEIOU]/.test(char)) {
      mouthPatterns.push(0.75)
    }
    // 英文辅音
    else if (/[bcdfghjklmnpqrstvwxyzBCDFGHJKLMNPQRSTVWXYZ]/.test(char)) {
      mouthPatterns.push(0.25)
    }
    // 其他字符（中文辅音等）
    else {
      mouthPatterns.push(0.45)
    }
  }

  const animate = () => {
    if (!lipSyncActive.value) return
    
    // 使用更复杂的口型动画算法
    // 1. 基础呼吸节奏（低频）- 模拟自然呼吸
    const breathCycle = Math.sin(frame * 0.05) * 0.08
    
    // 2. 说话节奏（中频）- 模拟音节
    const syllableCycle = Math.sin(frame * 0.15) * 0.15
    
    // 3. 微表情抖动（高频）- 让口型更自然
    const microCycle = Math.sin(frame * 0.4) * 0.05
    
    // 4. 基于文本内容的模式匹配
    let contentRatio = 0.3
    if (mouthPatterns.length > 0) {
      const patternIndex = Math.floor(frame * 0.3) % mouthPatterns.length
      contentRatio = mouthPatterns[patternIndex] * 0.5
    }
    
    // 5. 随机微动 - 让口型更自然
    const randomJitter = Math.sin(frame * 0.7 + Math.sin(frame * 0.3) * 2) * 0.03
    
    // 综合所有因素计算口型开合度
    const openRatio = Math.max(0.1, Math.min(0.95, 
      0.2 + breathCycle + syllableCycle + microCycle + contentRatio + randomJitter
    ))
    
    mouthOpenRatio.value = openRatio
    frame++
    lipAnimFrame = requestAnimationFrame(animate)
  }
  animate()
}

const stopLipSync = () => {
  lipSyncActive.value = false
  mouthOpenRatio.value = 0.2
  if (lipAnimFrame) {
    cancelAnimationFrame(lipAnimFrame)
    lipAnimFrame = null
  }
  if (lipSyncTimer) {
    clearTimeout(lipSyncTimer)
    lipSyncTimer = null
  }
}

// ==================== 语音识别 ====================
const isListening = ref(false)
let recognition: any = null
let voiceRetryCount = 0
const MAX_VOICE_RETRIES = 3
let mediaRecorder: MediaRecorder | null = null
let audioChunks: Blob[] = []
let useBackendASR = false  // 是否使用后端ASR

const startVoiceInput = () => {
  if (isListening.value) {
    stopVoiceRecognition()
    return
  }

  // 检测是否支持浏览器原生语音识别
  const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition
  
  if (SpeechRecognition && !useBackendASR) {
    // 尝试使用浏览器原生语音识别
    try {
      recognition = new SpeechRecognition()
      recognition.lang = 'zh-CN'
      recognition.continuous = false
      recognition.interimResults = true
      recognition.maxAlternatives = 1

      let finalText = ''

      recognition.onresult = (event: any) => {
        for (let i = event.resultIndex; i < event.results.length; i++) {
          const result = event.results[i]
          if (result.isFinal) {
            finalText += result[0].transcript
          }
        }
        if (finalText) {
          console.log('语音识别最终结果:', finalText)
          inputMessage.value = finalText
          setTimeout(() => sendMessage(), 300)
        }
      }

      recognition.onerror = (event: any) => {
        console.error('语音识别错误:', event.error)
        isListening.value = false
        if (event.error === 'not-allowed') {
          ElMessage.warning('请允许使用麦克风权限')
        } else if (event.error === 'no-speech') {
          ElMessage.info('未检测到语音，请重试')
        } else if (event.error === 'network' || event.error === 'service-not-allowed') {
          // network 错误：浏览器安全策略限制（非HTTPS环境），立即切换到后端ASR方案
          console.log('浏览器语音识别不可用（非HTTPS环境），切换到后端ASR方案')
          useBackendASR = true
          voiceRetryCount = 0
          ElMessage.info('正在切换到服务端语音识别...')
          // 直接调用后端ASR，不经过 setTimeout 避免时序问题
          setTimeout(() => {
            startBackendVoiceInput()
          }, 500)
        } else {
          ElMessage.error('语音识别失败: ' + event.error)
        }
      }

      recognition.onend = () => {
        console.log('语音识别结束')
        isListening.value = false
        // 如果已标记使用后端ASR但还没启动，自动启动
        if (useBackendASR && !mediaRecorder) {
          console.log('自动启动后端语音识别...')
          setTimeout(() => startBackendVoiceInput(), 200)
        }
      }

      recognition.start()
      isListening.value = true
      voiceRetryCount = 0
      ElMessage.success('请开始说话...')
      return
    } catch (error: any) {
      console.error('浏览器语音识别启动失败:', error)
      // 降级到后端ASR
      useBackendASR = true
    }
  }

  // 使用后端语音识别API（录音上传方案）
  if (useBackendASR) {
    startBackendVoiceInput()
  }
}

const startBackendVoiceInput = () => {
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    ElMessage.warning('您的浏览器不支持录音功能')
    return
  }

  audioChunks = []
  ElMessage.success('请开始说话...')

  navigator.mediaDevices.getUserMedia({ audio: true })
    .then(stream => {
      mediaRecorder = new MediaRecorder(stream, {
        mimeType: MediaRecorder.isTypeSupported('audio/webm') ? 'audio/webm' : 'audio/mp4'
      })
      
      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunks.push(event.data)
        }
      }

      mediaRecorder.onstop = async () => {
        // 停止所有音轨
        stream.getTracks().forEach(track => track.stop())
        
        if (audioChunks.length === 0) return
        
        const audioBlob = new Blob(audioChunks, { type: mediaRecorder?.mimeType || 'audio/webm' })
        audioChunks = []
        
        try {
          const formData = new FormData()
          formData.append('audio', audioBlob, 'recording.webm')
          
          const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000/api'
          const response = await fetch(`${API_BASE}/voice/recognize`, {
            method: 'POST',
            body: formData
          })
          const result = await response.json()
          
          if (result.success && result.text) {
            console.log('后端语音识别结果:', result.text)
            inputMessage.value = result.text
            setTimeout(() => sendMessage(), 300)
          } else {
            ElMessage.info('未识别到语音，请重试')
          }
        } catch (error) {
          console.error('后端语音识别失败:', error)
          ElMessage.error('语音识别失败，请使用文本输入')
        }
        
        isListening.value = false
      }

      mediaRecorder.onerror = () => {
        stream.getTracks().forEach(track => track.stop())
        isListening.value = false
        ElMessage.error('录音失败，请重试')
      }

      mediaRecorder.start()
      isListening.value = true
      
      // 5秒后自动停止录音
      setTimeout(() => {
        if (mediaRecorder && mediaRecorder.state === 'recording') {
          mediaRecorder.stop()
        }
      }, 5000)
    })
    .catch(error => {
      console.error('获取麦克风权限失败:', error)
      ElMessage.warning('请允许使用麦克风权限')
      isListening.value = false
    })
}

const stopVoiceRecognition = () => {
  if (recognition) {
    try { recognition.stop() } catch (e) { /* ignore */ }
    recognition = null
  }
  if (mediaRecorder && mediaRecorder.state === 'recording') {
    mediaRecorder.stop()
    mediaRecorder = null
  }
  isListening.value = false
}

// ==================== 超时处理 ====================
// 确保语音问答延迟<5秒
const API_TIMEOUT = 4000 // 4秒超时

const fetchWithTimeout = async (promise: Promise<any>, timeoutMs: number = API_TIMEOUT) => {
  const timeoutPromise = new Promise((_, reject) => {
    setTimeout(() => reject(new Error('请求超时')), timeoutMs)
  })
  return Promise.race([promise, timeoutPromise])
}

// ==================== 对话方法 ====================
const sendMessage = async () => {
  const message = inputMessage.value.trim()
  if (!message || isLoading.value) return

  currentQuestion.value = message
  messages.value.push({
    role: 'user',
    content: message,
    time: new Date().toLocaleTimeString()
  })
  inputMessage.value = ''
  isLoading.value = true

  if (sendWsMessage(message)) {
    return
  }

  try {
    // 使用超时控制，确保响应延迟<5秒
    const res: any = await fetchWithTimeout(touristApi.chat({ message }))
    messages.value.push({
      role: 'assistant',
      content: res.reply,
      time: new Date().toLocaleTimeString()
    })
    currentEmotion.value = res.emotion || 'neutral'
    speakText(res.reply)
  } catch (error: any) {
    if (error.message === '请求超时') {
      ElMessage.warning('响应时间较长，请稍候...')
      // 超时后重试一次
      try {
        const res: any = await touristApi.chat({ message })
        messages.value.push({
          role: 'assistant',
          content: res.reply,
          time: new Date().toLocaleTimeString()
        })
        currentEmotion.value = res.emotion || 'neutral'
        speakText(res.reply)
      } catch {
        ElMessage.error('对话请求超时，请稍后重试')
      }
    } else {
      ElMessage.error('对话请求失败，请稍后重试')
    }
  } finally {
    isLoading.value = false
    scrollToBottom()
  }
}

const sendQuickQuestion = (question: string) => {
  inputMessage.value = question
  sendMessage()
}

const clearChat = () => {
  messages.value = []
  currentEmotion.value = 'neutral'
  stopSpeaking()
}

const getRouteRecommendation = async () => {
  if (selectedInterests.value.length === 0) {
    ElMessage.warning('请至少选择一个兴趣')
    return
  }
  try {
    const res: any = await touristApi.recommendRoute({
      tourist_id: 1,
      interests: selectedInterests.value
    })
    recommendedRoutes.value = res.routes || []
    if (res.routes?.length === 0) {
      ElMessage.info('暂未找到匹配的路线')
    }
  } catch (error) {
    ElMessage.error('获取路线推荐失败')
  }
}

const goToAdmin = () => {
  window.open('/#/admin', '_blank')
}

const scrollToBottom = async () => {
  await nextTick()
  if (messageContainer.value) {
    messageContainer.value.scrollTop = messageContainer.value.scrollHeight
  }
}

// ==================== 计算属性 ====================
const emotionTagType = computed(() => {
  const types: Record<string, string> = {
    happy: 'success',
    neutral: 'info',
    concerned: 'warning',
    surprised: 'primary',
    thinking: ''
  }
  return types[currentEmotion.value] || 'info'
})

const emotionLabel = computed(() => {
  const labels: Record<string, string> = {
    happy: '开心',
    neutral: '平静',
    concerned: '关切',
    surprised: '惊讶',
    thinking: '思考',
    excited: '兴奋',
    welcome: '欢迎'
  }
  return labels[currentEmotion.value] || '平静'
})

// ==================== 生命周期 ====================
onMounted(async () => {
  connectWebSocket()

  if (window.speechSynthesis) {
    window.speechSynthesis.getVoices()
  }

  // 从后端加载数字人配置
  try {
    const config: any = await digitalHumanApi.getActiveConfig()
    if (config) {
      dhConfig.value = {
        hair_style: config.hair_style || 'long',
        hair_color: config.hair_color || '#4a3728',
        eye_color: config.eye_color || '#333333',
        skin_tone: config.skin_tone || '#ffe0bd',
        costume: config.costume || 'modern',
        costume_color: config.costume_color || '#5a6fd6',
        accessory: config.accessory || 'none',
        background_style: config.background_style || 'gradient',
        voice_speed: parseFloat(config.voice_speed) || 1.0,
        voice_pitch: parseFloat(config.voice_pitch) || 1.1,
        greeting: config.greeting || '您好！欢迎来到景区，我是您的智能导游，很高兴为您服务！',
        personality: config.personality || '热情、专业、耐心',
      }
      digitalHumanName.value = config.name || '小灵'
      console.log('已加载数字人配置:', config.name)
    }
  } catch (error) {
    console.error('加载数字人配置失败，使用默认配置:', error)
  }

  // 初始化 Canvas 2D 数字人引擎
  initDigitalHuman()

  try {
    const res: any = await touristApi.getScenicSpots()
    scenicSpots.value = (res && res.spots) ? res.spots : []
  } catch (error) {
    console.error('获取景点列表失败:', error)
  }
})


onUnmounted(() => {
  if (ws) { ws.close() }
  stopSpeaking()
  if (dhAnimFrame) { cancelAnimationFrame(dhAnimFrame) }
  if (lipAnimFrame) { cancelAnimationFrame(lipAnimFrame) }
})
</script>

<style scoped lang="scss">
.tourist-view {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.header {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  padding: 0 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);

  .header-content {
    max-width: 1400px;
    margin: 0 auto;
    height: 60px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .logo {
    display: flex;
    align-items: center;
    gap: 10px;

    .logo-text {
      font-size: 20px;
      font-weight: 700;
      background: linear-gradient(135deg, #409EFF, #764ba2);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }
  }
}

.main-content {
  flex: 1;
  display: flex;
  gap: 20px;
  padding: 20px;
  max-width: 1400px;
  margin: 0 auto;
  width: 100%;
  overflow: hidden;
}

.digital-human-section {
  width: 380px;
  flex-shrink: 0;
}

.digital-human-container {
  background: rgba(255, 255, 255, 0.95);
  border-radius: 16px;
  padding: 30px;
  text-align: center;
  backdrop-filter: blur(10px);
}

.avatar-area {
  margin-bottom: 20px;
}

.avatar-wrapper {
  position: relative;
  display: inline-block;
  transition: transform 0.3s ease;
  animation: breathe 4s ease-in-out infinite;

  &.speaking {
    animation: none;
    transform: scale(1.02);
  }
}

@keyframes breathe {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.008); }
}

.live2d-canvas {
  width: 280px;
  height: 340px;
  margin: 0 auto;
  border-radius: 16px;
  overflow: hidden;
  position: relative;
}

.dh-canvas {
  width: 280px;
  height: 340px;
  display: block;
  border-radius: 16px;
}

.emotion-badge {
  position: absolute;
  top: -5px;
  right: -5px;
}

.guide-info {
  h3 {
    font-size: 18px;
    margin-bottom: 4px;
    color: #303133;
  }

  .guide-title {
    font-size: 13px;
    color: #909399;
  }
}

.voice-status {
  margin-top: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;

  .voice-wave {
    display: flex;
    align-items: center;
    gap: 3px;
    height: 20px;

    .wave-bar {
      width: 3px;
      height: 100%;
      background: #409EFF;
      border-radius: 2px;
      animation: wave 0.5s ease-in-out infinite alternate;
    }
  }

  .voice-text {
    font-size: 12px;
    color: #909399;
  }
}

@keyframes wave {
  0% { height: 4px; }
  100% { height: 20px; }
}

.quick-questions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  justify-content: center;

  .quick-tag {
    cursor: pointer;
    transition: all 0.3s ease;

    &:hover, &.active {
      transform: scale(1.05);
    }
  }
}

.chat-section {
  flex: 1;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 16px;
  display: flex;
  flex-direction: column;
  backdrop-filter: blur(10px);
  overflow: hidden;
}

.chat-header {
  padding: 15px 20px;
  border-bottom: 1px solid #eee;
  display: flex;
  justify-content: space-between;
  align-items: center;

  .chat-title {
    font-size: 16px;
    font-weight: 600;
  }

  .header-right {
    display: flex;
    align-items: center;
    gap: 10px;
  }
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
}

.chat-empty {
  text-align: center;
  padding: 60px 20px;
  color: #909399;

  p {
    margin-top: 10px;
    font-size: 15px;
  }

  .empty-hint {
    font-size: 13px;
    color: #c0c4cc;
  }
}

.message-item {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;

  &.user {
    flex-direction: row-reverse;

    .message-bubble {
      background: linear-gradient(135deg, #409EFF, #667eea);
      color: white;
    }
  }
}

.message-avatar {
  flex-shrink: 0;
}

.message-bubble {
  max-width: 400px;
  padding: 12px 16px;
  border-radius: 12px;
  background: #f0f2f5;
  font-size: 14px;
  line-height: 1.6;

  &.loading {
    .dot {
      animation: dot 1.5s infinite;
      font-size: 24px;
      line-height: 0;

      &:nth-child(2) { animation-delay: 0.3s; }
      &:nth-child(3) { animation-delay: 0.6s; }
    }
  }
}

@keyframes dot {
  0%, 20% { opacity: 0; }
  50% { opacity: 1; }
  100% { opacity: 0; }
}

.message-meta {
  display: flex;
  align-items: center;
  gap: 4px;
  margin-top: 4px;
}

.message-time {
  font-size: 11px;
  color: #c0c4cc;
}

.chat-input {
  padding: 15px 20px;
  border-top: 1px solid #eee;
  background: #fafafa;

  .input-wrapper {
    margin-bottom: 10px;
  }

  .input-actions {
    display: flex;
    justify-content: flex-end;
    gap: 10px;
  }
}

.route-dialog {
  .dialog-desc {
    margin-bottom: 15px;
    color: #606266;
  }

  .interest-group {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    margin-bottom: 15px;
  }

  .recommend-btn {
    width: 100%;
    margin-bottom: 20px;
  }

  .route-results {
    h4 {
      margin-bottom: 10px;
    }
  }

  .route-card {
    margin-bottom: 10px;

    .route-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 8px;
    }

    .route-desc {
      font-size: 13px;
      color: #606266;
      margin-bottom: 8px;
    }

    .route-spots {
      display: flex;
      flex-wrap: wrap;
      gap: 5px;
    }
  }
}
</style>
