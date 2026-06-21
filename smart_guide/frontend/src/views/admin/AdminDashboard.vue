<template>
  <div class="admin-layout">
    <admin-sidebar />
    <div class="admin-main">
      <admin-header title="数据大屏" />

      <div class="dashboard-content">
        <!-- 概览统计 -->
        <div class="stat-cards">
          <el-card class="stat-card" v-for="stat in overviewStats" :key="stat.label">
            <div class="stat-item">
              <div class="stat-icon" :style="{ background: stat.color }">
                <el-icon :size="24" color="#fff"><component :is="stat.icon" /></el-icon>
              </div>
              <div class="stat-info">
                <span class="stat-number">{{ stat.value }}</span>
                <span class="stat-label">{{ stat.label }}</span>
              </div>
            </div>
          </el-card>
        </div>

        <div class="charts-row">
          <!-- 满意度趋势 -->
          <el-card class="chart-card" title="满意度趋势">
            <div ref="satisfactionChart" style="height: 300px"></div>
          </el-card>

          <!-- 情感分布 -->
          <el-card class="chart-card" title="游客情感分布">
            <div ref="emotionChart" style="height: 300px"></div>
          </el-card>
        </div>

        <div class="charts-row">
          <!-- 热门问答 -->
          <el-card class="chart-card" title="热门问答 Top 10">
            <div class="hot-questions">
              <div
                v-for="(q, index) in hotQuestions"
                :key="index"
                class="hot-question-item"
              >
                <span class="rank" :class="`rank-${index + 1}`">{{ index + 1 }}</span>
                <span class="question-text">{{ q.question }}</span>
                <el-tag size="small">{{ q.count }}次</el-tag>
              </div>
              <el-empty v-if="hotQuestions.length === 0" description="暂无数据" />
            </div>
          </el-card>

          <!-- 服务分布 -->
          <el-card class="chart-card" title="服务类型分布">
            <div ref="serviceChart" style="height: 300px"></div>
          </el-card>
        </div>

        <!-- 每日对话趋势 -->
        <el-card class="chart-card" title="每日对话趋势">
          <div ref="dailyTrendChart" style="height: 300px"></div>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick, h } from 'vue'
import { adminApi } from '@/api'
import AdminSidebar from '@/components/admin/AdminSidebar.vue'
import AdminHeader from '@/components/admin/AdminHeader.vue'
import * as echarts from 'echarts'
import { ChatDotSquare, Calendar, User, TrendCharts } from '@element-plus/icons-vue'

const overviewStats = ref([
  { label: '今日服务', value: '0', icon: ChatDotSquare, color: '#409EFF' },
  { label: '本周服务', value: '0', icon: Calendar, color: '#67C23A' },
  { label: '总游客数', value: '0', icon: User, color: '#E6A23C' },
  { label: '今日新增', value: '0', icon: TrendCharts, color: '#F56C6C' }
])

const hotQuestions = ref<any[]>([])
const satisfactionChart = ref<HTMLElement | null>(null)
const emotionChart = ref<HTMLElement | null>(null)
const serviceChart = ref<HTMLElement | null>(null)
const dailyTrendChart = ref<HTMLElement | null>(null)

const initCharts = (data: any) => {
  nextTick(() => {
    // 满意度趋势
    if (satisfactionChart.value && data.satisfaction_trend) {
      const chart = echarts.init(satisfactionChart.value)
      chart.setOption({
        tooltip: { trigger: 'axis' },
        xAxis: {
          type: 'category',
          data: data.satisfaction_trend.map((d: any) => d.date.slice(5))
        },
        yAxis: { type: 'value', min: 0, max: 5 },
        series: [{
          data: data.satisfaction_trend.map((d: any) => d.avg_rating),
          type: 'line',
          smooth: true,
          areaStyle: { opacity: 0.3 },
          itemStyle: { color: '#409EFF' }
        }]
      })
    }

    // 情感分布
    if (emotionChart.value && data.emotion_distribution) {
      const chart = echarts.init(emotionChart.value)
      const ed = data.emotion_distribution
      chart.setOption({
        tooltip: { trigger: 'item' },
        series: [{
          type: 'pie',
          radius: ['40%', '70%'],
          data: [
            { value: ed.positive || 0, name: '正面', itemStyle: { color: '#67C23A' } },
            { value: ed.neutral || 0, name: '中性', itemStyle: { color: '#909399' } },
            { value: ed.negative || 0, name: '负面', itemStyle: { color: '#F56C6C' } }
          ],
          label: { formatter: '{b}: {c}' }
        }]
      })
    }

    // 服务分布
    if (serviceChart.value && data.service_distribution) {
      const chart = echarts.init(serviceChart.value)
      chart.setOption({
        tooltip: { trigger: 'axis' },
        xAxis: { type: 'category', data: data.service_distribution.map((d: any) => d.type) },
        yAxis: { type: 'value' },
        series: [{
          data: data.service_distribution.map((d: any) => d.count),
          type: 'bar',
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: '#667eea' },
              { offset: 1, color: '#764ba2' }
            ])
          }
        }]
      })
    }

    // 每日对话趋势
    if (dailyTrendChart.value && data.daily_trend) {
      const chart = echarts.init(dailyTrendChart.value)
      chart.setOption({
        tooltip: { trigger: 'axis' },
        xAxis: {
          type: 'category',
          data: data.daily_trend.map((d: any) => d.date.slice(5))
        },
        yAxis: { type: 'value' },
        series: [{
          data: data.daily_trend.map((d: any) => d.count),
          type: 'line',
          smooth: true,
          areaStyle: { opacity: 0.3 },
          itemStyle: { color: '#67C23A' }
        }]
      })
    }
  })
}

onMounted(async () => {
  try {
    const res: any = await adminApi.getDashboard()
    if (res.overview) {
      overviewStats.value = [
        { label: '今日服务', value: res.overview.today_services || '0', icon: ChatDotSquare, color: '#409EFF' },
        { label: '本周服务', value: res.overview.week_services || '0', icon: Calendar, color: '#67C23A' },
        { label: '总游客数', value: res.overview.total_tourists || '0', icon: User, color: '#E6A23C' },
        { label: '今日新增', value: res.overview.today_tourists || '0', icon: TrendCharts, color: '#F56C6C' }
      ]
    }
    hotQuestions.value = res.hot_questions || []
    initCharts(res)
  } catch (error) {
    console.error('获取数据大屏失败:', error)
  }
})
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

.dashboard-content {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
}

.stat-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 20px;
}

.stat-card {
  .stat-item {
    display: flex;
    align-items: center;
    gap: 15px;
  }

  .stat-icon {
    width: 50px;
    height: 50px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .stat-info {
    display: flex;
    flex-direction: column;

    .stat-number {
      font-size: 24px;
      font-weight: 700;
      color: #303133;
    }

    .stat-label {
      font-size: 13px;
      color: #909399;
    }
  }
}

.charts-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  margin-bottom: 20px;
}

.chart-card {
  :deep(.el-card__header) {
    font-weight: 600;
    font-size: 15px;
  }
}

.hot-questions {
  .hot-question-item {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 8px 0;
    border-bottom: 1px solid #f0f0f0;

    &:last-child { border-bottom: none; }

    .rank {
      width: 24px;
      height: 24px;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 12px;
      font-weight: 600;
      background: #f0f2f5;
      color: #909399;

      &.rank-1 { background: #f56c6c; color: #fff; }
      &.rank-2 { background: #e6a23c; color: #fff; }
      &.rank-3 { background: #409eff; color: #fff; }
    }

    .question-text {
      flex: 1;
      font-size: 13px;
      color: #606266;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
  }
}
</style>
