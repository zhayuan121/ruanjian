<template>
  <div class="digital-human-config">
    <div class="page-header">
      <h2>数字人形象管理</h2>
      <p class="subtitle">可配置数字人的外观、服装、声音等，使其更贴合景区文化特色</p>
    </div>

    <div class="config-layout">
      <!-- 左侧：实时预览 -->
      <div class="preview-panel">
        <div class="preview-card">
          <h3><el-icon><View /></el-icon> 实时预览</h3>
          <div class="preview-container">
            <canvas ref="previewCanvas" width="280" height="360" class="preview-canvas"></canvas>
          </div>
          <div class="preview-info">
            <p><strong>{{ currentConfig.name }}</strong></p>
            <p class="personality">{{ currentConfig.personality }}</p>
            <div class="emotion-preview">
              <span v-for="em in emotions" :key="em.key"
                :class="['emotion-tag', previewEmotion === em.key ? 'active' : '']"
                @click="previewEmotion = em.key">
                {{ em.label }}
              </span>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧：配置表单 -->
      <div class="config-panel">
        <el-tabs v-model="activeTab" type="border-card">
          <!-- 基本设置 -->
          <el-tab-pane label="基本设置" name="basic">
            <el-form label-width="100px" size="small">
              <el-form-item label="导游名称">
                <el-input v-model="currentConfig.name" placeholder="如：小苏" />
              </el-form-item>
              <el-form-item label="个性描述">
                <el-input v-model="currentConfig.personality" type="textarea" :rows="2"
                  placeholder="如：热情、专业、耐心" />
              </el-form-item>
              <el-form-item label="欢迎语">
                <el-input v-model="currentConfig.greeting" type="textarea" :rows="2"
                  placeholder="您好！欢迎来到景区..." />
              </el-form-item>
            </el-form>
          </el-tab-pane>

          <!-- 外观配置 -->
          <el-tab-pane label="外观" name="appearance">
            <el-form label-width="100px" size="small">
              <el-form-item label="发型">
                <el-radio-group v-model="currentConfig.hair_style" @change="redrawPreview">
                  <el-radio-button value="long">长发</el-radio-button>
                  <el-radio-button value="short">短发</el-radio-button>
                  <el-radio-button value="ponytail">马尾</el-radio-button>
                  <el-radio-button value="bun">发髻</el-radio-button>
                  <el-radio-button value="braid">辫子</el-radio-button>
                </el-radio-group>
              </el-form-item>
              <el-form-item label="发色">
                <el-color-picker v-model="currentConfig.hair_color" @change="redrawPreview" />
                <span class="color-label">{{ currentConfig.hair_color }}</span>
              </el-form-item>
              <el-form-item label="肤色">
                <el-color-picker v-model="currentConfig.skin_tone" @change="redrawPreview" />
                <span class="color-label">{{ currentConfig.skin_tone }}</span>
              </el-form-item>
              <el-form-item label="眼睛颜色">
                <el-color-picker v-model="currentConfig.eye_color" @change="redrawPreview" />
                <span class="color-label">{{ currentConfig.eye_color }}</span>
              </el-form-item>
              <el-form-item label="配饰">
                <el-radio-group v-model="currentConfig.accessory" @change="redrawPreview">
                  <el-radio-button value="none">无</el-radio-button>
                  <el-radio-button value="glasses">眼镜</el-radio-button>
                  <el-radio-button value="hat">帽子</el-radio-button>
                  <el-radio-button value="flower">头花</el-radio-button>
                  <el-radio-button value="earring">耳环</el-radio-button>
                </el-radio-group>
              </el-form-item>
            </el-form>
          </el-tab-pane>

          <!-- 服装配置 -->
          <el-tab-pane label="服装" name="costume">
            <el-form label-width="100px" size="small">
              <el-form-item label="服装风格">
                <el-radio-group v-model="currentConfig.costume" @change="redrawPreview">
                  <el-radio-button value="modern">现代职业装</el-radio-button>
                  <el-radio-button value="hanfu">汉服</el-radio-button>
                  <el-radio-button value="ethnic">民族服饰</el-radio-button>
                  <el-radio-button value="professional">专业西装</el-radio-button>
                  <el-radio-button value="casual">休闲装</el-radio-button>
                </el-radio-group>
              </el-form-item>
              <el-form-item label="服装颜色">
                <el-color-picker v-model="currentConfig.costume_color" @change="redrawPreview" />
                <span class="color-label">{{ currentConfig.costume_color }}</span>
              </el-form-item>
              <el-form-item label="背景风格">
                <el-radio-group v-model="currentConfig.background_style" @change="redrawPreview">
                  <el-radio-button value="gradient">渐变</el-radio-button>
                  <el-radio-button value="scenic">景区风景</el-radio-button>
                  <el-radio-button value="solid">纯色</el-radio-button>
                  <el-radio-button value="transparent">透明</el-radio-button>
                </el-radio-group>
              </el-form-item>
            </el-form>
          </el-tab-pane>

          <!-- 声音配置 -->
          <el-tab-pane label="声音" name="voice">
            <el-form label-width="100px" size="small">
              <el-form-item label="音色">
                <el-radio-group v-model="currentConfig.voice_type">
                  <el-radio-button value="xiaoyun">温柔女声</el-radio-button>
                  <el-radio-button value="xiaogang">沉稳男声</el-radio-button>
                  <el-radio-button value="xiaomei">甜美女声</el-radio-button>
                  <el-radio-button value="xiaoming">清亮男声</el-radio-button>
                </el-radio-group>
              </el-form-item>
              <el-form-item label="语速">
                <el-slider v-model="voiceSpeed" :min="0.5" :max="2.0" :step="0.1"
                  show-input size="small" />
                <span class="slider-hint">{{ voiceSpeed === 1.0 ? '标准' : voiceSpeed < 1 ? '偏慢' : '偏快' }}</span>
              </el-form-item>
              <el-form-item label="音调">
                <el-slider v-model="voicePitch" :min="0.5" :max="2.0" :step="0.1"
                  show-input size="small" />
                <span class="slider-hint">{{ voicePitch === 1.0 ? '标准' : voicePitch < 1 ? '低沉' : '高亢' }}</span>
              </el-form-item>
              <el-form-item label="试听">
                <el-button type="primary" @click="previewVoice" :disabled="!previewText.trim()">
                  <el-icon><Headset /></el-icon> 播放试听
                </el-button>
                <el-input v-model="previewText" placeholder="输入试听文本" style="width: 300px; margin-left: 10px;" size="small" />
              </el-form-item>
            </el-form>
          </el-tab-pane>
        </el-tabs>

        <!-- 操作按钮 -->
        <div class="action-bar">
          <el-button type="primary" @click="saveConfig" :loading="saving">
            <el-icon><Check /></el-icon> 保存配置
          </el-button>
          <el-button @click="resetConfig">重置</el-button>
          <el-button type="success" @click="applyToTourist" :loading="applying">
            <el-icon><VideoCamera /></el-icon> 应用到游客端
          </el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, watch, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { View, Check, Headset, VideoCamera } from '@element-plus/icons-vue'
import { digitalHumanApi } from '../../api/index'

// ==================== 状态 ====================
const activeTab = ref('basic')
const saving = ref(false)
const applying = ref(false)
const previewEmotion = ref('neutral')
const previewText = ref('您好，欢迎来到景区，我是您的智能导游！')
const voiceSpeed = ref(1.0)
const voicePitch = ref(1.1)

const emotions = [
  { key: 'neutral', label: '平静' },
  { key: 'happy', label: '开心' },
  { key: 'surprised', label: '惊讶' },
  { key: 'concerned', label: '关切' },
  { key: 'thinking', label: '思考' },
  { key: 'excited', label: '兴奋' },
]

const defaultConfig = {
  id: 0,
  name: '默认导游',
  model_type: 'canvas2d',
  hair_style: 'long',
  hair_color: '#4a3728',
  eye_color: '#333333',
  skin_tone: '#ffe0bd',
  costume: 'modern',
  costume_color: '#5a6fd6',
  accessory: 'none',
  voice_type: 'xiaoyun',
  voice_speed: 1.0,
  voice_pitch: 1.1,
  background_style: 'gradient',
  greeting: '您好！欢迎来到景区，我是您的智能导游，很高兴为您服务！',
  personality: '热情、专业、耐心',
  is_active: true,
}

const currentConfig = reactive({ ...defaultConfig })

// ==================== Canvas 预览 ====================
const previewCanvas = ref<HTMLCanvasElement | null>(null)
let previewCtx: CanvasRenderingContext2D | null = null
let previewAnimFrame = 0
let previewTime = 0
let previewBlinkTimer = 0
let previewIsBlinking = false

const redrawPreview = () => {
  if (previewAnimFrame) cancelAnimationFrame(previewAnimFrame)
  animatePreview()
}

const drawPreview = () => {
  if (!previewCtx || !previewCanvas.value) return
  const ctx = previewCtx
  const w = 280, h = 360
  const emotion = previewEmotion.value
  const cfg = currentConfig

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
    // 简单风景背景
    const grad = ctx.createLinearGradient(0, 0, 0, h)
    grad.addColorStop(0, '#87CEEB')
    grad.addColorStop(0.6, '#90EE90')
    ctx.fillStyle = grad
    ctx.fillRect(0, 0, w, h)
    // 山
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

  // 身体
  ctx.fillStyle = costumeColor
  ctx.beginPath()
  ctx.ellipse(140, 250, 55, 40, 0, 0, Math.PI * 2)
  ctx.fill()

  // 衣领 - 根据服装风格
  if (cfg.costume === 'hanfu') {
    // 汉服交领
    ctx.fillStyle = '#c0392b'
    ctx.beginPath()
    ctx.moveTo(120, 220)
    ctx.lineTo(140, 260)
    ctx.lineTo(160, 220)
    ctx.closePath()
    ctx.fill()
    // 右衽
    ctx.fillStyle = '#e74c3c'
    ctx.beginPath()
    ctx.moveTo(140, 220)
    ctx.lineTo(160, 255)
    ctx.lineTo(170, 220)
    ctx.closePath()
    ctx.fill()
  } else if (cfg.costume === 'ethnic') {
    // 民族服饰 - 绣花边
    ctx.strokeStyle = '#f1c40f'
    ctx.lineWidth = 3
    ctx.beginPath()
    ctx.ellipse(140, 250, 50, 35, 0, 0, Math.PI * 2)
    ctx.stroke()
    // 领口装饰
    ctx.fillStyle = '#f1c40f'
    ctx.beginPath()
    ctx.arc(140, 235, 4, 0, Math.PI * 2)
    ctx.fill()
  } else {
    // 现代/职业/休闲 - 简单衣领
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
    // 长发
    ctx.beginPath()
    ctx.arc(140, 130, 80, Math.PI, 0)
    ctx.fill()
    // 两侧长发
    ctx.beginPath()
    ctx.ellipse(68, 155, 18, 65, 0.2, 0, Math.PI * 2)
    ctx.fill()
    ctx.beginPath()
    ctx.ellipse(212, 155, 18, 65, -0.2, 0, Math.PI * 2)
    ctx.fill()
    // 刘海
    ctx.beginPath()
    ctx.ellipse(140, 98, 55, 22, 0, Math.PI, 0)
    ctx.fill()
  } else if (cfg.hair_style === 'short') {
    // 短发
    ctx.beginPath()
    ctx.arc(140, 128, 78, Math.PI, 0)
    ctx.fill()
    // 刘海
    ctx.beginPath()
    ctx.ellipse(140, 100, 50, 18, 0, Math.PI, 0)
    ctx.fill()
  } else if (cfg.hair_style === 'ponytail') {
    // 马尾
    ctx.beginPath()
    ctx.arc(140, 130, 78, Math.PI, 0)
    ctx.fill()
    ctx.beginPath()
    ctx.ellipse(140, 98, 55, 20, 0, Math.PI, 0)
    ctx.fill()
    // 马尾辫
    ctx.beginPath()
    ctx.ellipse(200, 170, 15, 50, -0.5, 0, Math.PI * 2)
    ctx.fill()
  } else if (cfg.hair_style === 'bun') {
    // 发髻
    ctx.beginPath()
    ctx.arc(140, 132, 78, Math.PI, 0)
    ctx.fill()
    ctx.beginPath()
    ctx.ellipse(140, 98, 55, 18, 0, Math.PI, 0)
    ctx.fill()
    // 发髻顶部
    ctx.beginPath()
    ctx.arc(140, 72, 25, 0, Math.PI * 2)
    ctx.fill()
  } else if (cfg.hair_style === 'braid') {
    // 辫子
    ctx.beginPath()
    ctx.arc(140, 130, 78, Math.PI, 0)
    ctx.fill()
    ctx.beginPath()
    ctx.ellipse(140, 98, 55, 20, 0, Math.PI, 0)
    ctx.fill()
    // 两侧辫子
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
    // 头花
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
  else if (emotion === 'excited') browYOffset = -3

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
  if (previewIsBlinking) eyeScaleY = 0.1
  else if (emotion === 'happy') eyeScaleY = 0.6
  else if (emotion === 'surprised') eyeScaleY = 1.3
  else if (emotion === 'excited') eyeScaleY = 0.7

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

  // === 嘴巴 ===
  if (emotion === 'happy') {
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
  } else if (emotion === 'excited') {
    ctx.beginPath()
    ctx.arc(140, 172, 14, 0.1, Math.PI - 0.1)
    ctx.strokeStyle = '#e88'
    ctx.lineWidth = 3
    ctx.stroke()
  } else if (emotion === 'concerned') {
    ctx.beginPath()
    ctx.arc(140, 182, 8, -0.1, Math.PI + 0.1)
    ctx.strokeStyle = '#e88'
    ctx.lineWidth = 2.5
    ctx.stroke()
  } else {
    ctx.beginPath()
    ctx.arc(140, 176, 8, 0.2, Math.PI - 0.2)
    ctx.strokeStyle = '#e88'
    ctx.lineWidth = 2.5
    ctx.stroke()
  }
}

const animatePreview = () => {
  previewTime += 0.016
  previewBlinkTimer += 0.016
  if (previewBlinkTimer > 3 + Math.random() * 2 && !previewIsBlinking) {
    previewIsBlinking = true
    setTimeout(() => { previewIsBlinking = false }, 150)
    previewBlinkTimer = 0
  }
  drawPreview()
  previewAnimFrame = requestAnimationFrame(animatePreview)
}

// ==================== 声音预览 ====================
const previewVoice = () => {
  if (!window.speechSynthesis || !previewText.value.trim()) return
  window.speechSynthesis.cancel()
  const utterance = new SpeechSynthesisUtterance(previewText.value)
  utterance.lang = 'zh-CN'
  utterance.rate = voiceSpeed.value
  utterance.pitch = voicePitch.value
  utterance.volume = 1.0
  const voices = window.speechSynthesis.getVoices()
  const zhVoice = voices.find(v => v.lang.includes('zh'))
  if (zhVoice) utterance.voice = zhVoice
  window.speechSynthesis.speak(utterance)
}

// ==================== 保存与加载 ====================
const loadConfig = async () => {
  try {
    const res: any = await digitalHumanApi.getActiveConfig()
    if (res) {
      Object.assign(currentConfig, res)
      voiceSpeed.value = parseFloat(res.voice_speed) || 1.0
      voicePitch.value = parseFloat(res.voice_pitch) || 1.1
    }
  } catch (e) {
    console.error('加载配置失败:', e)
  }
}

const saveConfig = async () => {
  saving.value = true
  try {
    const data = {
      ...currentConfig,
      voice_speed: String(voiceSpeed.value),
      voice_pitch: String(voicePitch.value),
    }
    if (currentConfig.id) {
      await digitalHumanApi.updateConfig(currentConfig.id, data)
    } else {
      const res: any = await digitalHumanApi.createConfig(data)
      currentConfig.id = res.id
    }
    ElMessage.success('配置保存成功！')
  } catch (e: any) {
    ElMessage.error('保存失败: ' + (e.message || '未知错误'))
  } finally {
    saving.value = false
  }
}

const applyToTourist = async () => {
  applying.value = true
  try {
    // 先保存，然后设置为激活
    const data = {
      ...currentConfig,
      voice_speed: String(voiceSpeed.value),
      voice_pitch: String(voicePitch.value),
      is_active: true,
    }
    if (currentConfig.id) {
      await digitalHumanApi.updateConfig(currentConfig.id, data)
    } else {
      const res: any = await digitalHumanApi.createConfig(data)
      currentConfig.id = res.id
    }
    ElMessage.success('✅ 已应用到游客端！刷新游客页面即可看到新形象。')
  } catch (e: any) {
    ElMessage.error('应用失败: ' + (e.message || '未知错误'))
  } finally {
    applying.value = false
  }
}


const resetConfig = () => {
  Object.assign(currentConfig, defaultConfig)
  voiceSpeed.value = 1.0
  voicePitch.value = 1.1
  redrawPreview()
  ElMessage.info('已重置为默认配置')
}

// ==================== 生命周期 ====================
onMounted(() => {
  nextTick(() => {
    const canvas = previewCanvas.value
    if (canvas) {
      previewCtx = canvas.getContext('2d')
      loadConfig().then(() => {
        redrawPreview()
      })
    }
  })
})

// 监听表情变化重绘
watch(previewEmotion, () => { redrawPreview() })
</script>

<style scoped>
.digital-human-config {
  padding: 20px;
  height: 100%;
  overflow-y: auto;
}

.page-header {
  margin-bottom: 20px;
}

.page-header h2 {
  margin: 0 0 8px 0;
  font-size: 22px;
  color: #303133;
}

.subtitle {
  color: #909399;
  font-size: 14px;
  margin: 0;
}

.config-layout {
  display: flex;
  gap: 20px;
  align-items: flex-start;
}

.preview-panel {
  flex: 0 0 320px;
  position: sticky;
  top: 20px;
}

.preview-card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.08);
}

.preview-card h3 {
  margin: 0 0 15px 0;
  font-size: 16px;
  display: flex;
  align-items: center;
  gap: 6px;
}

.preview-container {
  display: flex;
  justify-content: center;
  margin-bottom: 15px;
}

.preview-canvas {
  border-radius: 12px;
  box-shadow: 0 4px 15px rgba(0,0,0,0.1);
}

.preview-info {
  text-align: center;
}

.preview-info p {
  margin: 5px 0;
}

.personality {
  color: #909399;
  font-size: 13px;
}

.emotion-preview {
  display: flex;
  gap: 6px;
  justify-content: center;
  margin-top: 10px;
  flex-wrap: wrap;
}

.emotion-tag {
  padding: 3px 10px;
  border-radius: 12px;
  font-size: 12px;
  background: #f0f2f5;
  color: #606266;
  cursor: pointer;
  transition: all 0.3s;
}

.emotion-tag:hover {
  background: #ecf5ff;
  color: #409eff;
}

.emotion-tag.active {
  background: #409eff;
  color: #fff;
  transform: scale(1.05);
}

.config-panel {
  flex: 1;
  min-width: 0;
}

.color-label {
  margin-left: 10px;
  font-size: 12px;
  color: #909399;
  font-family: monospace;
}

.slider-hint {
  font-size: 12px;
  color: #909399;
  margin-left: 10px;
}

.action-bar {
  margin-top: 20px;
  display: flex;
  gap: 10px;
  justify-content: flex-end;
  padding: 15px 0;
  border-top: 1px solid #ebeef5;
}

:deep(.el-tabs--border-card) {
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
}

:deep(.el-form-item) {
  margin-bottom: 18px;
}

:deep(.el-radio-button__inner) {
  font-size: 12px;
  padding: 8px 12px;
}
</style>
