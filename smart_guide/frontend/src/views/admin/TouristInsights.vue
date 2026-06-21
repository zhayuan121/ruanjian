<template>
  <div class="admin-layout">
    <admin-sidebar />
    <div class="admin-main">
      <admin-header title="游客洞察" />

      <div class="page-container">
        <!-- 情感分析 -->
        <el-card class="insight-card">
          <template #header>
            <div class="card-header">
              <span>情感分析</span>
              <el-radio-group v-model="analysisDays" size="small" @change="loadInsights">
                <el-radio-button :value="7">7天</el-radio-button>
                <el-radio-button :value="30">30天</el-radio-button>
              </el-radio-group>
            </div>
          </template>
          <div class="sentiment-grid">
            <div class="sentiment-item positive">
              <div class="sentiment-icon">
                <el-icon :size="32" color="#67C23A"><Smile /></el-icon>
              </div>
              <div class="sentiment-data">
                <span class="number">{{ sentimentData.positive }}</span>
                <span class="label">正面</span>
              </div>
            </div>
            <div class="sentiment-item neutral">
              <div class="sentiment-icon">
                <el-icon :size="32" color="#909399"><Minus /></el-icon>
              </div>
              <div class="sentiment-data">
                <span class="number">{{ sentimentData.neutral }}</span>
                <span class="label">中性</span>
              </div>
            </div>
            <div class="sentiment-item negative">
              <div class="sentiment-icon">
                <el-icon :size="32" color="#F56C6C"><WarningFilled /></el-icon>
              </div>
              <div class="sentiment-data">
                <span class="number">{{ sentimentData.negative }}</span>
                <span class="label">负面</span>
              </div>
            </div>
          </div>
        </el-card>

        <!-- 游客关注点 -->
        <el-card class="insight-card">
          <template #header>
            <span>游客关注点分析</span>
          </template>
          <div class="focus-list">
            <div v-for="item in touristFocus" :key="item.keyword" class="focus-item">
              <span class="keyword">{{ item.keyword }}</span>
              <el-progress
                :percentage="Math.min(item.frequency / maxFrequency * 100, 100)"
                :stroke-width="8"
                :color="focusColor(item.frequency)"
              />
              <span class="frequency">{{ item.frequency }}次</span>
            </div>
            <el-empty v-if="touristFocus.length === 0" description="暂无数据" />
          </div>
        </el-card>

        <!-- 满意度 -->
        <el-card class="insight-card">
          <template #header>
            <span>满意度统计</span>
          </template>
          <div class="satisfaction-content">
            <div class="avg-rating">
              <span class="rating-number">{{ satisfaction.avg_rating }}</span>
              <span class="rating-label">平均评分</span>
            </div>
            <div class="rating-distribution">
              <div v-for="i in 5" :key="i" class="rating-row">
                <span class="star-label">{{ i }}星</span>
                <el-progress
                  :percentage="getRatingPercentage(i)"
                  :stroke-width="12"
                  :color="ratingColor(i)"
                />
                <span class="rating-count">{{ satisfaction.rating_distribution?.[i] || 0 }}</span>
              </div>
            </div>
          </div>
        </el-card>

        <!-- 服务建议 -->
        <el-card class="insight-card">
          <template #header>
            <span>服务优化建议</span>
          </template>
          <div class="suggestions">
            <div v-for="(suggestion, index) in suggestions" :key="index" class="suggestion-item">
              <el-icon color="#E6A23C"><Warning /></el-icon>
              <span>{{ suggestion }}</span>
            </div>
            <el-empty v-if="suggestions.length === 0" description="暂无建议" />
          </div>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { adminApi } from '@/api'
import AdminSidebar from '@/components/admin/AdminSidebar.vue'
import AdminHeader from '@/components/admin/AdminHeader.vue'

const analysisDays = ref(7)
const sentimentData = ref({ positive: 0, neutral: 0, negative: 0 })
const touristFocus = ref<any[]>([])
const satisfaction = ref<any>({ avg_rating: 0, rating_distribution: {} })
const suggestions = ref<string[]>([])
const maxFrequency = ref(1)

const focusColor = (freq: number) => {
  if (freq > 10) return '#F56C6C'
  if (freq > 5) return '#E6A23C'
  return '#409EFF'
}

const ratingColor = (rating: number) => {
  const colors: Record<number, string> = { 1: '#F56C6C', 2: '#E6A23C', 3: '#409EFF', 4: '#67C23A', 5: '#67C23A' }
  return colors[rating] || '#409EFF'
}

const getRatingPercentage = (rating: number) => {
  const total = Object.values(satisfaction.value.rating_distribution || {}).reduce((a: any, b: any) => a + b, 0) as number
  if (total === 0) return 0
  return ((satisfaction.value.rating_distribution?.[rating] || 0) / total) * 100
}

const loadInsights = async () => {
  try {
    const res: any = await adminApi.getTouristInsights(analysisDays.value)
    if (res.sentiment_analysis) {
      sentimentData.value = {
        positive: res.sentiment_analysis.positive || 0,
        neutral: res.sentiment_analysis.neutral || 0,
        negative: res.sentiment_analysis.negative || 0
      }
    }
    touristFocus.value = res.tourist_focus || []
    if (touristFocus.value.length > 0) {
      maxFrequency.value = Math.max(...touristFocus.value.map((f: any) => f.frequency))
    }
    satisfaction.value = res.satisfaction || { avg_rating: 0, rating_distribution: {} }
    suggestions.value = res.suggestions || []
  } catch (error) {
    console.error('获取游客洞察失败:', error)
  }
}

onMounted(loadInsights)
</script>

<style scoped lang="scss">
.admin-layout {
  display: flex;
  height: 100vh;
}

.admin-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.insight-card {
  margin-bottom: 20px;

  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
}

.sentiment-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}

.sentiment-item {
  text-align: center;
  padding: 20px;

  .sentiment-icon { margin-bottom: 10px; }

  .sentiment-data {
    .number {
      font-size: 32px;
      font-weight: 700;
      display: block;
    }

    .label {
      font-size: 14px;
      color: #909399;
    }
  }

  &.positive .number { color: #67C23A; }
  &.neutral .number { color: #909399; }
  &.negative .number { color: #F56C6C; }
}

.focus-list {
  .focus-item {
    display: flex;
    align-items: center;
    gap: 15px;
    padding: 8px 0;

    .keyword {
      width: 100px;
      font-size: 14px;
      font-weight: 500;
    }

    .el-progress {
      flex: 1;
    }

    .frequency {
      width: 60px;
      text-align: right;
      font-size: 13px;
      color: #909399;
    }
  }
}

.satisfaction-content {
  .avg-rating {
    text-align: center;
    margin-bottom: 20px;

    .rating-number {
      font-size: 48px;
      font-weight: 700;
      color: #E6A23C;
      display: block;
    }

    .rating-label {
      font-size: 14px;
      color: #909399;
    }
  }

  .rating-row {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 8px;

    .star-label {
      width: 40px;
      font-size: 13px;
    }

    .el-progress {
      flex: 1;
    }

    .rating-count {
      width: 40px;
      text-align: right;
      font-size: 13px;
      color: #909399;
    }
  }
}

.suggestions {
  .suggestion-item {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px 0;
    border-bottom: 1px solid #f0f0f0;

    &:last-child { border-bottom: none; }

    span {
      font-size: 14px;
      color: #606266;
    }
  }
}
</style>
