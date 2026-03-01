<template>
  <div class="dashboard-container page-container">
    <!-- Welcome Header -->
    <div class="welcome-header animate-fade-in">
      <div class="welcome-content">
        <h1 class="welcome-title">
          <span class="greeting">{{ getGreeting() }}</span>
          <span class="username">{{ userName }}</span>
        </h1>
        <p class="welcome-subtitle">欢迎回到智慧农业管理平台</p>
      </div>
      <div class="welcome-illustration">
        <div class="sun-icon"></div>
        <div class="cloud cloud-1"></div>
        <div class="cloud cloud-2"></div>
      </div>
    </div>

    <!-- Statistics Cards -->
    <div class="stats-grid animate-slide-up stagger-1">
      <div class="stat-card stat-card-farms">
        <div class="stat-card-content">
          <div class="stat-icon-wrapper">
            <div class="stat-icon">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>
                <polyline points="9 22 9 12 15 12 15 22"/>
              </svg>
            </div>
            <div class="stat-pulse"></div>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ stats.farmCount }}</span>
            <span class="stat-label">农场数量</span>
          </div>
        </div>
        <div class="stat-decoration"></div>
      </div>

      <div class="stat-card stat-card-devices">
        <div class="stat-card-content">
          <div class="stat-icon-wrapper">
            <div class="stat-icon">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <rect x="4" y="4" width="16" height="16" rx="2" ry="2"/>
                <rect x="9" y="9" width="6" height="6"/>
                <line x1="9" y1="1" x2="9" y2="4"/>
                <line x1="15" y1="1" x2="15" y2="4"/>
                <line x1="9" y1="20" x2="9" y2="23"/>
                <line x1="15" y1="20" x2="15" y2="23"/>
                <line x1="20" y1="9" x2="23" y2="9"/>
                <line x1="20" y1="14" x2="23" y2="14"/>
                <line x1="1" y1="9" x2="4" y2="9"/>
                <line x1="1" y1="14" x2="4" y2="14"/>
              </svg>
            </div>
            <div class="stat-pulse"></div>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ deviceStats.online }}<span class="stat-divider">/</span>{{ deviceStats.total }}</span>
            <span class="stat-label">在线设备</span>
          </div>
        </div>
        <div class="stat-decoration"></div>
        <div class="stat-badge stat-badge-success" v-if="deviceStats.online > 0">
          <span class="status-dot online"></span>
          在线
        </div>
      </div>

      <div class="stat-card stat-card-crops">
        <div class="stat-card-content">
          <div class="stat-icon-wrapper">
            <div class="stat-icon">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M7 20h10"/>
                <path d="M10 20c5.5-2.5.8-6.4 3-10"/>
                <path d="M9.5 9.4c1.1.8 1.8 2.2 2.3 3.7-2 .4-3.5.4-4.8-.3-1.2-.6-2.3-1.9-3-4.2 2.8-.5 4.4 0 5.5.8z"/>
                <path d="M14.1 6a7 7 0 0 0-1.1 4c1.9-.1 3.3-.6 4.3-1.4 1-1 1.6-2.3 1.7-4.6-2.7.1-4 1-4.9 2z"/>
              </svg>
            </div>
            <div class="stat-pulse"></div>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ cropStats.total }}</span>
            <span class="stat-label">作物数量</span>
          </div>
        </div>
        <div class="stat-decoration"></div>
      </div>

      <div class="stat-card stat-card-alerts" :class="{ 'has-alerts': alertStats.active > 0 }">
        <div class="stat-card-content">
          <div class="stat-icon-wrapper">
            <div class="stat-icon">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/>
                <path d="M13.73 21a2 2 0 0 1-3.46 0"/>
              </svg>
            </div>
            <div class="stat-pulse" v-if="alertStats.active > 0"></div>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ alertStats.active }}</span>
            <span class="stat-label">活动预警</span>
          </div>
        </div>
        <div class="stat-decoration"></div>
        <div class="stat-badge stat-badge-warning" v-if="alertStats.active > 0">
          需处理
        </div>
      </div>
    </div>

    <!-- Main Content Grid -->
    <div class="content-grid">
      <!-- Chart Section -->
      <div class="chart-section card-hover-lift animate-slide-up stagger-2">
        <div class="section-card">
          <div class="section-header">
            <div class="section-title">
              <div class="title-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>
                </svg>
              </div>
              <div>
                <h3>环境数据趋势</h3>
                <p class="section-subtitle">实时监测数据可视化</p>
              </div>
            </div>
            <div class="metric-tabs">
              <button
                v-for="metric in metrics"
                :key="metric.value"
                :class="['metric-tab', { active: chartMetric === metric.value }]"
                @click="chartMetric = metric.value"
              >
                {{ metric.label }}
              </button>
            </div>
          </div>
          <div class="chart-wrapper">
            <div ref="chartRef" class="chart-container"></div>
          </div>
        </div>
      </div>

      <!-- Realtime Data Section -->
      <div class="realtime-section card-hover-lift animate-slide-up stagger-3">
        <div class="section-card">
          <div class="section-header">
            <div class="section-title">
              <div class="title-icon title-icon-accent">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <circle cx="12" cy="12" r="10"/>
                  <polyline points="12 6 12 12 16 14"/>
                </svg>
              </div>
              <div>
                <h3>实时环境数据</h3>
                <p class="section-subtitle">最新传感器读数</p>
              </div>
            </div>
            <div class="live-indicator">
              <span class="live-dot"></span>
              <span>实时</span>
            </div>
          </div>
          <div class="realtime-content">
            <div v-if="realtimeData.length" class="realtime-list">
              <div
                v-for="(item, index) in realtimeData.slice(0, 5)"
                :key="item.device_id"
                class="realtime-item"
                :style="{ animationDelay: `${index * 0.1}s` }"
              >
                <div class="realtime-header">
                  <span class="device-name">{{ item.device_name }}</span>
                  <span class="record-time">{{ formatDate(item.recorded_at, 'HH:mm:ss') }}</span>
                </div>
                <div class="realtime-metrics">
                  <div class="metric-chip" v-if="item.temperature">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <path d="M14 14.76V3.5a2.5 2.5 0 0 0-5 0v11.26a4.5 4.5 0 1 0 5 0z"/>
                    </svg>
                    <span>{{ item.temperature }}°C</span>
                  </div>
                  <div class="metric-chip" v-if="item.humidity">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <path d="M12 2.69l5.66 5.66a8 8 0 1 1-11.31 0z"/>
                    </svg>
                    <span>{{ item.humidity }}%</span>
                  </div>
                  <div class="metric-chip" v-if="item.soil_moisture">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
                    </svg>
                    <span>{{ item.soil_moisture }}%</span>
                  </div>
                </div>
              </div>
            </div>
            <div v-else class="empty-state">
              <div class="empty-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                  <path d="M20 7h-9"/>
                  <path d="M14 17H5"/>
                  <circle cx="17" cy="17" r="3"/>
                  <circle cx="7" cy="7" r="3"/>
                </svg>
              </div>
              <p>暂无实时数据</p>
              <span>设备正在连接中...</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Alerts Section -->
      <div class="alerts-section card-hover-lift animate-slide-up stagger-4">
        <div class="section-card">
          <div class="section-header">
            <div class="section-title">
              <div class="title-icon title-icon-warning">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>
                  <line x1="12" y1="9" x2="12" y2="13"/>
                  <line x1="12" y1="17" x2="12.01" y2="17"/>
                </svg>
              </div>
              <div>
                <h3>最近预警</h3>
                <p class="section-subtitle">需要关注的安全提醒</p>
              </div>
            </div>
            <button class="view-all-btn" @click="$router.push('/alert/list')">
              查看全部
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="9 18 15 12 9 6"/>
              </svg>
            </button>
          </div>
          <div class="alerts-content">
            <div v-if="recentAlerts.length" class="alerts-list">
              <div
                v-for="(alert, index) in recentAlerts"
                :key="alert.id"
                class="alert-item"
                :class="`alert-${alert.alert_level}`"
                :style="{ animationDelay: `${index * 0.05}s` }"
              >
                <div class="alert-indicator"></div>
                <div class="alert-content">
                  <div class="alert-header">
                    <span class="alert-title">{{ alert.title }}</span>
                    <span class="alert-time">{{ formatDate(alert.triggered_at, 'MM-DD HH:mm') }}</span>
                  </div>
                  <div class="alert-tags">
                    <span class="alert-tag" :class="`tag-${alert.alert_level}`">
                      {{ alertLevelLabels[alert.alert_level] }}
                    </span>
                    <span class="alert-tag" :class="`tag-${alert.status}`">
                      {{ alertStatusLabels[alert.status] }}
                    </span>
                  </div>
                </div>
              </div>
            </div>
            <div v-else class="empty-state empty-state-compact">
              <div class="empty-icon-small">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                  <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>
                  <polyline points="22 4 12 14.01 9 11.01"/>
                </svg>
              </div>
              <p>暂无预警</p>
            </div>
          </div>
        </div>
      </div>

      <!-- AI Decisions Section -->
      <div class="ai-section card-hover-lift animate-slide-up stagger-5">
        <div class="section-card section-card-ai">
          <div class="section-header">
            <div class="section-title">
              <div class="title-icon title-icon-ai">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M12 2L2 7l10 5 10-5-10-5z"/>
                  <path d="M2 17l10 5 10-5"/>
                  <path d="M2 12l10 5 10-5"/>
                </svg>
              </div>
              <div>
                <h3>AI决策建议</h3>
                <p class="section-subtitle">智能分析推荐</p>
              </div>
            </div>
            <button class="view-all-btn" @click="$router.push('/ai-decision')">
              查看全部
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="9 18 15 12 9 6"/>
              </svg>
            </button>
          </div>
          <div class="ai-content">
            <div v-if="aiDecisions.length" class="ai-list">
              <div
                v-for="(decision, index) in aiDecisions"
                :key="decision.id"
                class="ai-item"
                :style="{ animationDelay: `${index * 0.1}s` }"
              >
                <div class="ai-item-header">
                  <div class="decision-type-badge" :style="{ background: getDecisionTypeColor(decision.decision_type) }">
                    <component :is="getDecisionIcon(decision.decision_type)" />
                  </div>
                  <div class="ai-item-info">
                    <span class="ai-item-title">{{ decision.title }}</span>
                    <div class="ai-item-meta">
                      <span class="priority-badge" :class="`priority-${decision.priority}`">
                        {{ priorityLabels[decision.priority] }}
                      </span>
                      <span class="ai-item-time">{{ formatDate(decision.created_at, 'MM-DD HH:mm') }}</span>
                    </div>
                  </div>
                </div>
                <p class="ai-item-recommendation">{{ decision.recommendation }}</p>
                <div class="ai-item-footer">
                  <div class="confidence-bar">
                    <div class="confidence-fill" :style="{ width: `${(decision.confidence || 0.8) * 100}%` }"></div>
                  </div>
                  <span class="confidence-label">置信度: {{ Math.round((decision.confidence || 0.8) * 100) }}%</span>
                </div>
              </div>
            </div>
            <div v-else class="empty-state empty-state-compact">
              <div class="empty-icon-small">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                  <circle cx="12" cy="12" r="10"/>
                  <path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/>
                  <line x1="12" y1="17" x2="12.01" y2="17"/>
                </svg>
              </div>
              <p>暂无AI决策</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, watch, h } from 'vue'
import * as echarts from 'echarts'
import { deviceApi, sensorApi, cropApi, alertApi, alertLevelLabels, alertStatusLabels } from '@/api'
import {
  aiDecisionApi,
  decisionTypeLabels,
  priorityLabels,
  getDecisionTypeColor,
  getPriorityType,
  type AIDecisionWithDetails,
} from '@/api/ai'
import { useFarmStore, useUserStore } from '@/stores'
import { formatDate } from '@/utils'

const farmStore = useFarmStore()
const userStore = useUserStore()

const chartRef = ref<HTMLElement>()
const chartMetric = ref('temperature')
let chart: echarts.ECharts | null = null

const userName = computed(() => userStore.userName)

const metrics = [
  { value: 'temperature', label: '温度' },
  { value: 'humidity', label: '湿度' },
  { value: 'soil_moisture', label: '土壤' },
]

const stats = ref({
  farmCount: 0,
})

const deviceStats = ref({
  total: 0,
  online: 0,
  offline: 0,
  fault: 0,
})

const cropStats = ref({
  total: 0,
  by_status: {},
  by_category: {},
})

const alertStats = ref({
  total: 0,
  active: 0,
  by_level: {},
  by_type: {},
})

const realtimeData = ref<any[]>([])
const recentAlerts = ref<any[]>([])
const aiDecisions = ref<AIDecisionWithDetails[]>([])

let refreshTimer: number | null = null

function getGreeting() {
  const hour = new Date().getHours()
  if (hour < 6) return '夜深了，'
  if (hour < 9) return '早上好，'
  if (hour < 12) return '上午好，'
  if (hour < 14) return '中午好，'
  if (hour < 18) return '下午好，'
  if (hour < 22) return '晚上好，'
  return '夜深了，'
}

function getDecisionIcon(type: string) {
  const icons: Record<string, any> = {
    irrigation: () => h('svg', { viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'stroke-width': '2' }, [
      h('path', { d: 'M12 2.69l5.66 5.66a8 8 0 1 1-11.31 0z' })
    ]),
    fertilization: () => h('svg', { viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'stroke-width': '2' }, [
      h('path', { d: 'M7 21h10' }),
      h('path', { d: 'M12 21V11' }),
      h('path', { d: 'M12 11a5 5 0 0 0-5-5c0 3.5 2 5 5 5' }),
      h('path', { d: 'M12 11a5 5 0 0 1 5-5c0 3.5-2 5-5 5' })
    ]),
    pest_control: () => h('svg', { viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'stroke-width': '2' }, [
      h('path', { d: 'M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z' })
    ]),
    harvest: () => h('svg', { viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'stroke-width': '2' }, [
      h('path', { d: 'M6.5 6.5L12 12l5.5-5.5' }),
      h('path', { d: 'M12 12v10' }),
      h('path', { d: 'M4 22h16' })
    ]),
    yield_prediction: () => h('svg', { viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'stroke-width': '2' }, [
      h('polyline', { points: '22 12 18 12 15 21 9 3 6 12 2 12' })
    ]),
    planting: () => h('svg', { viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'stroke-width': '2' }, [
      h('path', { d: 'M7 20h10' }),
      h('path', { d: 'M10 20c5.5-2.5.8-6.4 3-10' }),
      h('path', { d: 'M9.5 9.4c1.1.8 1.8 2.2 2.3 3.7-2 .4-3.5.4-4.8-.3-1.2-.6-2.3-1.9-3-4.2 2.8-.5 4.4 0 5.5.8z' })
    ]),
  }
  return icons[type] || icons.planting
}

async function fetchStats() {
  try {
    deviceStats.value = await deviceApi.getDeviceStats()
    cropStats.value = await cropApi.getCropStats()
    alertStats.value = await alertApi.getAlertStats()
    stats.value.farmCount = farmStore.farms.length
  } catch (error) {
    console.error('Failed to fetch stats:', error)
  }
}

async function fetchRealtimeData() {
  try {
    const farmId = farmStore.currentFarm?.id
    realtimeData.value = await sensorApi.getRealtimeData(farmId)
  } catch (error) {
    console.error('Failed to fetch realtime data:', error)
  }
}

async function fetchRecentAlerts() {
  try {
    const response = await alertApi.getAlerts({ limit: 5 })
    recentAlerts.value = response.items
  } catch (error) {
    console.error('Failed to fetch alerts:', error)
  }
}

async function fetchAIDecisions() {
  try {
    aiDecisions.value = await aiDecisionApi.getRealtime(undefined, 5)
  } catch (error) {
    console.error('Failed to fetch AI decisions:', error)
  }
}

async function fetchChartData() {
  if (!realtimeData.value.length || !chartRef.value) return

  const deviceId = realtimeData.value[0].device_id
  if (!deviceId) return

  try {
    const response = await sensorApi.getTimeseries(deviceId, chartMetric.value)

    if (!chart) {
      chart = echarts.init(chartRef.value)
    }

    const metricConfig: Record<string, { color: string; name: string }> = {
      temperature: { color: '#e0a718', name: '温度' },
      humidity: { color: '#3069b9', name: '湿度' },
      soil_moisture: { color: '#359658', name: '土壤湿度' },
    }

    const config = metricConfig[chartMetric.value] || metricConfig.temperature

    const option = {
      grid: {
        top: 40,
        right: 20,
        bottom: 30,
        left: 50,
      },
      tooltip: {
        trigger: 'axis',
        backgroundColor: 'rgba(255, 255, 255, 0.95)',
        borderColor: '#e9edeb',
        borderWidth: 1,
        textStyle: {
          color: '#242d27',
        },
        formatter: (params: any) => {
          const point = params[0]
          return `
            <div style="padding: 4px 8px;">
              <div style="font-weight: 600; margin-bottom: 4px;">${point.axisValue}</div>
              <div style="display: flex; align-items: center; gap: 8px;">
                <span style="display: inline-block; width: 8px; height: 8px; border-radius: 50%; background: ${config.color};"></span>
                <span>${config.name}: <strong>${point.value}</strong> ${response.unit || ''}</span>
              </div>
            </div>
          `
        },
      },
      xAxis: {
        type: 'category',
        data: response.data.map((d) => formatDate(d.time, 'HH:mm')),
        axisLine: {
          lineStyle: {
            color: '#d3dbd6',
          },
        },
        axisTick: {
          show: false,
        },
        axisLabel: {
          color: '#65756a',
          fontSize: 12,
        },
      },
      yAxis: {
        type: 'value',
        name: response.unit || '',
        nameTextStyle: {
          color: '#65756a',
          fontSize: 12,
        },
        axisLine: {
          show: false,
        },
        axisTick: {
          show: false,
        },
        axisLabel: {
          color: '#65756a',
          fontSize: 12,
        },
        splitLine: {
          lineStyle: {
            color: '#e9edeb',
            type: 'dashed',
          },
        },
      },
      series: [
        {
          type: 'line',
          data: response.data.map((d) => d.value),
          smooth: true,
          symbol: 'circle',
          symbolSize: 6,
          lineStyle: {
            width: 3,
            color: config.color,
          },
          itemStyle: {
            color: config.color,
            borderWidth: 2,
            borderColor: '#fff',
          },
          areaStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: `${config.color}30` },
              { offset: 1, color: `${config.color}05` },
            ]),
          },
        },
      ],
    }

    chart.setOption(option)
  } catch (error) {
    console.error('Failed to fetch chart data:', error)
  }
}

async function refreshData() {
  await Promise.all([
    fetchStats(),
    fetchRealtimeData(),
    fetchRecentAlerts(),
    fetchAIDecisions(),
  ])
  await fetchChartData()
}

watch(chartMetric, () => {
  fetchChartData()
})

onMounted(() => {
  refreshData()
  refreshTimer = window.setInterval(refreshData, 30000)
})

onUnmounted(() => {
  if (refreshTimer) {
    clearInterval(refreshTimer)
  }
  if (chart) {
    chart.dispose()
  }
})
</script>

<style scoped lang="scss">
@import '@/assets/styles/variables';

.dashboard-container {
  padding-bottom: $space-8;
}

// ==================== Welcome Header ====================

.welcome-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: $space-6 $space-8;
  background: $gradient-primary;
  border-radius: $radius-2xl;
  margin-bottom: $space-6;
  position: relative;
  overflow: hidden;

  &::before {
    content: '';
    position: absolute;
    top: 0;
    right: 0;
    bottom: 0;
    left: 0;
    background: url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23ffffff' fill-opacity='0.05'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E");
    opacity: 0.3;
  }
}

.welcome-content {
  position: relative;
  z-index: 1;
}

.welcome-title {
  font-family: $font-display;
  font-size: $text-3xl;
  font-weight: $font-bold;
  color: #fff;
  margin: 0 0 $space-2 0;

  .greeting {
    opacity: 0.9;
  }

  .username {
    color: $color-accent-400;
  }
}

.welcome-subtitle {
  color: rgba(255, 255, 255, 0.8);
  font-size: $text-base;
  margin: 0;
}

.welcome-illustration {
  position: relative;
  width: 120px;
  height: 80px;

  .sun-icon {
    position: absolute;
    right: 0;
    top: 0;
    width: 40px;
    height: 40px;
    background: $color-accent-400;
    border-radius: $radius-full;
    box-shadow: 0 0 30px rgba($color-accent-400, 0.5);
    animation: float 3s ease-in-out infinite;
  }

  .cloud {
    position: absolute;
    background: rgba(255, 255, 255, 0.2);
    border-radius: $radius-xl;

    &.cloud-1 {
      width: 60px;
      height: 24px;
      bottom: 20px;
      left: 0;
      animation: float 4s ease-in-out infinite;
      animation-delay: 0.5s;
    }

    &.cloud-2 {
      width: 40px;
      height: 16px;
      bottom: 0;
      left: 30px;
      animation: float 3.5s ease-in-out infinite;
      animation-delay: 1s;
    }
  }
}

// ==================== Statistics Grid ====================

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: $space-5;
  margin-bottom: $space-6;

  @media (max-width: 1200px) {
    grid-template-columns: repeat(2, 1fr);
  }

  @media (max-width: 640px) {
    grid-template-columns: 1fr;
  }
}

.stat-card {
  background: #fff;
  border-radius: $radius-xl;
  padding: $space-6;
  position: relative;
  overflow: hidden;
  box-shadow: $shadow-md;
  transition: all $transition-base;

  &:hover {
    transform: translateY(-4px);
    box-shadow: $shadow-xl;

    .stat-pulse {
      animation: pulse-glow 2s ease-in-out infinite;
    }
  }

  &.has-alerts {
    .stat-icon-wrapper {
      animation: pulse-glow 2s ease-in-out infinite;
    }
  }
}

.stat-card-content {
  display: flex;
  align-items: center;
  gap: $space-4;
  position: relative;
  z-index: 1;
}

.stat-icon-wrapper {
  position: relative;
  width: 56px;
  height: 56px;
}

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: $radius-lg;
  display: flex;
  align-items: center;
  justify-content: center;

  svg {
    width: 28px;
    height: 28px;
  }
}

.stat-pulse {
  position: absolute;
  inset: 0;
  border-radius: $radius-lg;
  opacity: 0;
}

.stat-info {
  display: flex;
  flex-direction: column;
}

.stat-value {
  font-family: $font-display;
  font-size: $text-3xl;
  font-weight: $font-bold;
  color: $color-neutral-800;
  line-height: 1;

  .stat-divider {
    color: $color-neutral-400;
    margin: 0 2px;
  }
}

.stat-label {
  font-size: $text-sm;
  color: $color-neutral-500;
  margin-top: $space-1;
}

.stat-decoration {
  position: absolute;
  right: -20px;
  bottom: -20px;
  width: 100px;
  height: 100px;
  border-radius: $radius-full;
  opacity: 0.1;
}

.stat-badge {
  position: absolute;
  top: $space-3;
  right: $space-3;
  padding: $space-1 $space-3;
  border-radius: $radius-full;
  font-size: $text-xs;
  font-weight: $font-medium;
  display: flex;
  align-items: center;
  gap: $space-1;

  &.stat-badge-success {
    background: $color-success-light;
    color: $color-success;
  }

  &.stat-badge-warning {
    background: $color-warning-light;
    color: darken($color-warning, 20%);
  }
}

// Stat card variants
.stat-card-farms {
  .stat-icon {
    background: $gradient-primary;
    color: #fff;
  }
  .stat-pulse {
    background: $color-primary-500;
  }
  .stat-decoration {
    background: $color-primary-500;
  }
}

.stat-card-devices {
  .stat-icon {
    background: linear-gradient(135deg, #3069b9 0%, #275595 100%);
    color: #fff;
  }
  .stat-pulse {
    background: #3069b9;
  }
  .stat-decoration {
    background: #3069b9;
  }
}

.stat-card-crops {
  .stat-icon {
    background: linear-gradient(135deg, #359658 0%, #2d7a4c 100%);
    color: #fff;
  }
  .stat-pulse {
    background: #359658;
  }
  .stat-decoration {
    background: #359658;
  }
}

.stat-card-alerts {
  .stat-icon {
    background: linear-gradient(135deg, #e0a718 0%, #bf8d13 100%);
    color: #fff;
  }
  .stat-pulse {
    background: #e0a718;
  }
  .stat-decoration {
    background: #e0a718;
  }
}

// ==================== Content Grid ====================

.content-grid {
  display: grid;
  grid-template-columns: 2fr 1fr;
  grid-template-rows: auto auto;
  gap: $space-5;

  @media (max-width: 1200px) {
    grid-template-columns: 1fr;
  }
}

.section-card {
  background: #fff;
  border-radius: $radius-xl;
  box-shadow: $shadow-md;
  overflow: hidden;
  height: 100%;
  display: flex;
  flex-direction: column;

  &.section-card-ai {
    background: linear-gradient(135deg, rgba($color-primary-50, 0.5) 0%, rgba($color-accent-50, 0.3) 100%);
    border: 1px solid rgba($color-primary-200, 0.5);
  }
}

.section-header {
  padding: $space-5 $space-6;
  border-bottom: 1px solid $color-neutral-100;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.section-title {
  display: flex;
  align-items: center;
  gap: $space-3;

  h3 {
    font-family: $font-display;
    font-size: $text-lg;
    font-weight: $font-semibold;
    color: $color-neutral-800;
    margin: 0;
  }

  .section-subtitle {
    font-size: $text-sm;
    color: $color-neutral-500;
    margin: 0;
  }
}

.title-icon {
  width: 40px;
  height: 40px;
  border-radius: $radius-lg;
  background: $gradient-primary;
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;

  svg {
    width: 20px;
    height: 20px;
  }

  &.title-icon-accent {
    background: linear-gradient(135deg, $color-accent-400 0%, $color-accent-600 100%);
  }

  &.title-icon-warning {
    background: linear-gradient(135deg, $color-warning 0%, darken($color-warning, 15%) 100%);
  }

  &.title-icon-ai {
    background: $gradient-nature;
  }
}

.view-all-btn {
  display: flex;
  align-items: center;
  gap: $space-1;
  padding: $space-2 $space-4;
  border: none;
  background: $color-neutral-50;
  color: $color-primary-500;
  font-size: $text-sm;
  font-weight: $font-medium;
  border-radius: $radius-lg;
  cursor: pointer;
  transition: all $transition-fast;

  svg {
    width: 16px;
    height: 16px;
  }

  &:hover {
    background: $color-primary-100;
    color: $color-primary-600;
  }
}

// ==================== Chart Section ====================

.chart-section {
  grid-row: span 2;
}

.chart-wrapper {
  padding: $space-4 $space-6 $space-6;
  flex: 1;
}

.chart-container {
  height: 320px;
}

.metric-tabs {
  display: flex;
  gap: $space-2;
}

.metric-tab {
  padding: $space-2 $space-4;
  border: 1px solid $color-neutral-200;
  background: #fff;
  color: $color-neutral-600;
  font-size: $text-sm;
  font-weight: $font-medium;
  border-radius: $radius-lg;
  cursor: pointer;
  transition: all $transition-fast;

  &:hover {
    border-color: $color-primary-300;
    color: $color-primary-500;
  }

  &.active {
    background: $color-primary-500;
    border-color: $color-primary-500;
    color: #fff;
  }
}

// ==================== Realtime Section ====================

.realtime-content {
  padding: $space-4 $space-6 $space-6;
  flex: 1;
  overflow: auto;
  @include custom-scrollbar;
}

.live-indicator {
  display: flex;
  align-items: center;
  gap: $space-2;
  font-size: $text-sm;
  color: $color-success;
  font-weight: $font-medium;
}

.live-dot {
  width: 8px;
  height: 8px;
  background: $color-success;
  border-radius: $radius-full;
  animation: pulse-glow 2s ease-in-out infinite;
}

.realtime-list {
  display: flex;
  flex-direction: column;
  gap: $space-3;
}

.realtime-item {
  padding: $space-4;
  background: $color-neutral-50;
  border-radius: $radius-lg;
  animation: slide-up 0.3s ease-out forwards;
  opacity: 0;
}

.realtime-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: $space-3;
}

.device-name {
  font-weight: $font-semibold;
  color: $color-neutral-800;
}

.record-time {
  font-size: $text-xs;
  color: $color-neutral-400;
  font-family: $font-mono;
}

.realtime-metrics {
  display: flex;
  flex-wrap: wrap;
  gap: $space-2;
}

.metric-chip {
  display: inline-flex;
  align-items: center;
  gap: $space-1;
  padding: $space-1 $space-3;
  background: #fff;
  border: 1px solid $color-neutral-200;
  border-radius: $radius-full;
  font-size: $text-sm;
  color: $color-neutral-700;

  svg {
    width: 14px;
    height: 14px;
    color: $color-primary-500;
  }
}

// ==================== Alerts Section ====================

.alerts-content {
  padding: $space-4 $space-6 $space-6;
  flex: 1;
}

.alerts-list {
  display: flex;
  flex-direction: column;
  gap: $space-3;
}

.alert-item {
  display: flex;
  gap: $space-3;
  padding: $space-4;
  background: $color-neutral-50;
  border-radius: $radius-lg;
  border-left: 3px solid transparent;
  animation: slide-up 0.3s ease-out forwards;
  opacity: 0;

  &.alert-info {
    border-left-color: $color-info;
  }

  &.alert-warning {
    border-left-color: $color-warning;
  }

  &.alert-error,
  &.alert-critical {
    border-left-color: $color-danger;
  }
}

.alert-indicator {
  width: 8px;
  height: 8px;
  border-radius: $radius-full;
  margin-top: 6px;
  flex-shrink: 0;
}

.alert-info .alert-indicator { background: $color-info; }
.alert-warning .alert-indicator { background: $color-warning; }
.alert-error .alert-indicator,
.alert-critical .alert-indicator { background: $color-danger; }

.alert-content {
  flex: 1;
  min-width: 0;
}

.alert-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: $space-2;
}

.alert-title {
  font-weight: $font-medium;
  color: $color-neutral-800;
  @include truncate(1);
}

.alert-time {
  font-size: $text-xs;
  color: $color-neutral-400;
  white-space: nowrap;
  margin-left: $space-3;
}

.alert-tags {
  display: flex;
  gap: $space-2;
}

.alert-tag {
  padding: $space-1 $space-2;
  border-radius: $radius-sm;
  font-size: $text-xs;
  font-weight: $font-medium;

  &.tag-info {
    background: $color-info-light;
    color: $color-info;
  }

  &.tag-warning {
    background: $color-warning-light;
    color: darken($color-warning, 20%);
  }

  &.tag-error,
  &.tag-critical {
    background: $color-danger-light;
    color: $color-danger;
  }

  &.tag-active {
    background: $color-danger-light;
    color: $color-danger;
  }

  &.tag-acknowledged {
    background: $color-warning-light;
    color: darken($color-warning, 20%);
  }

  &.tag-resolved {
    background: $color-success-light;
    color: $color-success;
  }
}

// ==================== AI Section ====================

.ai-content {
  padding: $space-4 $space-6 $space-6;
  flex: 1;
}

.ai-list {
  display: flex;
  flex-direction: column;
  gap: $space-3;
}

.ai-item {
  padding: $space-4;
  background: rgba(255, 255, 255, 0.8);
  border-radius: $radius-lg;
  border: 1px solid rgba($color-primary-200, 0.3);
  animation: slide-up 0.3s ease-out forwards;
  opacity: 0;
}

.ai-item-header {
  display: flex;
  gap: $space-3;
  margin-bottom: $space-3;
}

.decision-type-badge {
  width: 36px;
  height: 36px;
  border-radius: $radius-lg;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  flex-shrink: 0;

  svg {
    width: 18px;
    height: 18px;
  }
}

.ai-item-info {
  flex: 1;
  min-width: 0;
}

.ai-item-title {
  font-weight: $font-semibold;
  color: $color-neutral-800;
  display: block;
  margin-bottom: $space-1;
  @include truncate(1);
}

.ai-item-meta {
  display: flex;
  align-items: center;
  gap: $space-2;
}

.priority-badge {
  padding: 2px $space-2;
  border-radius: $radius-sm;
  font-size: $text-xs;
  font-weight: $font-medium;

  &.priority-5 {
    background: $color-danger-light;
    color: $color-danger;
  }

  &.priority-4 {
    background: $color-warning-light;
    color: darken($color-warning, 20%);
  }

  &.priority-3 {
    background: $color-info-light;
    color: $color-info;
  }

  &.priority-2,
  &.priority-1 {
    background: $color-neutral-100;
    color: $color-neutral-600;
  }
}

.ai-item-time {
  font-size: $text-xs;
  color: $color-neutral-400;
}

.ai-item-recommendation {
  font-size: $text-sm;
  color: $color-neutral-600;
  margin: 0 0 $space-3 0;
  line-height: $leading-relaxed;
  @include truncate(2);
}

.ai-item-footer {
  display: flex;
  align-items: center;
  gap: $space-3;
}

.confidence-bar {
  flex: 1;
  height: 4px;
  background: $color-neutral-100;
  border-radius: $radius-full;
  overflow: hidden;
}

.confidence-fill {
  height: 100%;
  background: $gradient-nature;
  border-radius: $radius-full;
  transition: width $transition-base;
}

.confidence-label {
  font-size: $text-xs;
  color: $color-neutral-500;
  white-space: nowrap;
}

// ==================== Empty States ====================

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: $space-10;
  text-align: center;

  &.empty-state-compact {
    padding: $space-6;
  }

  p {
    font-size: $text-base;
    font-weight: $font-medium;
    color: $color-neutral-600;
    margin: 0 0 $space-1 0;
  }

  span {
    font-size: $text-sm;
    color: $color-neutral-400;
  }
}

.empty-icon {
  width: 64px;
  height: 64px;
  margin-bottom: $space-4;
  color: $color-neutral-300;

  svg {
    width: 100%;
    height: 100%;
  }
}

.empty-icon-small {
  width: 40px;
  height: 40px;
  margin-bottom: $space-2;
  color: $color-neutral-300;

  svg {
    width: 100%;
    height: 100%;
  }
}

// ==================== Animations ====================

@keyframes slide-up {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>
