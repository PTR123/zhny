<template>
  <div class="ai-decision-page page-container">
    <!-- Page Header -->
    <div class="page-header animate-fade-in">
      <div class="header-content">
        <div class="header-title">
          <div class="title-icon-wrapper">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 2L2 7l10 5 10-5-10-5z"/>
              <path d="M2 17l10 5 10-5"/>
              <path d="M2 12l10 5 10-5"/>
            </svg>
          </div>
          <div>
            <h1>AI决策中心</h1>
            <p class="header-subtitle">智能分析 · 精准决策 · 科学管理</p>
          </div>
        </div>
        <button class="generate-btn" @click="handleGenerate" :disabled="generating">
          <svg v-if="!generating" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M12 2v4m0 12v4M4.93 4.93l2.83 2.83m8.48 8.48l2.83 2.83M2 12h4m12 0h4M4.93 19.07l2.83-2.83m8.48-8.48l2.83-2.83"/>
          </svg>
          <svg v-else class="spinning" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="10"/>
            <path d="M12 6v6l4 2"/>
          </svg>
          {{ generating ? '生成中...' : '生成决策' }}
        </button>
      </div>
    </div>

    <!-- Stats Section -->
    <div class="stats-section animate-slide-up stagger-1">
      <div class="stats-grid">
        <div class="stat-card stat-pending" :class="{ active: filters.status === 'pending' }" @click="filterByStatus('pending')">
          <div class="stat-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="10"/>
              <polyline points="12 6 12 12 16 14"/>
            </svg>
          </div>
          <div class="stat-content">
            <span class="stat-value">{{ stats.pending }}</span>
            <span class="stat-label">待处理</span>
          </div>
          <div class="stat-indicator" v-if="stats.pending > 0"></div>
        </div>

        <div class="stat-card stat-executed" :class="{ active: filters.status === 'executed' }" @click="filterByStatus('executed')">
          <div class="stat-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>
              <polyline points="22 4 12 14.01 9 11.01"/>
            </svg>
          </div>
          <div class="stat-content">
            <span class="stat-value">{{ stats.executed }}</span>
            <span class="stat-label">已执行</span>
          </div>
        </div>

        <div class="stat-card stat-dismissed" :class="{ active: filters.status === 'dismissed' }" @click="filterByStatus('dismissed')">
          <div class="stat-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="10"/>
              <line x1="15" y1="9" x2="9" y2="15"/>
              <line x1="9" y1="9" x2="15" y2="15"/>
            </svg>
          </div>
          <div class="stat-content">
            <span class="stat-value">{{ stats.dismissed }}</span>
            <span class="stat-label">已忽略</span>
          </div>
        </div>

        <div class="stat-card stat-total" :class="{ active: !filters.status }" @click="filterByStatus(undefined)">
          <div class="stat-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/>
              <polyline points="3.27 6.96 12 12.01 20.73 6.96"/>
              <line x1="12" y1="22.08" x2="12" y2="12"/>
            </svg>
          </div>
          <div class="stat-content">
            <span class="stat-value">{{ stats.total }}</span>
            <span class="stat-label">全部决策</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Filter Bar -->
    <div class="filter-bar animate-slide-up stagger-2">
      <div class="filter-group">
        <div class="filter-item">
          <label>农场</label>
          <select v-model="filters.farm_id" class="filter-select">
            <option :value="undefined">全部农场</option>
            <option v-for="farm in farms" :key="farm.id" :value="farm.id">
              {{ farm.name }}
            </option>
          </select>
        </div>

        <div class="filter-item">
          <label>决策类型</label>
          <select v-model="filters.decision_type" class="filter-select">
            <option :value="undefined">全部类型</option>
            <option v-for="(label, key) in decisionTypeLabels" :key="key" :value="key">
              {{ label }}
            </option>
          </select>
        </div>

        <div class="filter-item">
          <label>优先级</label>
          <select v-model="filters.priority" class="filter-select">
            <option :value="undefined">全部</option>
            <option v-for="(label, key) in priorityLabels" :key="key" :value="Number(key)">
              {{ label }}
            </option>
          </select>
        </div>
      </div>

      <div class="filter-actions">
        <button class="btn btn-secondary" @click="resetFilters">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/>
            <path d="M3 3v5h5"/>
          </svg>
          重置
        </button>
        <button class="btn btn-primary" @click="fetchDecisions">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="11" cy="11" r="8"/>
            <line x1="21" y1="21" x2="16.65" y2="16.65"/>
          </svg>
          查询
        </button>
      </div>
    </div>

    <!-- Decision Cards Grid -->
    <div v-loading="loading" class="decisions-grid animate-slide-up stagger-3">
      <template v-if="decisions.length">
        <div
          v-for="(decision, index) in decisions"
          :key="decision.id"
          class="decision-card"
          :class="`decision-${decision.status}`"
          :style="{ animationDelay: `${index * 0.05}s` }"
        >
          <!-- Card Header -->
          <div class="card-header">
            <div class="type-badge" :style="{ background: getDecisionTypeColor(decision.decision_type) }">
              <component :is="getDecisionIcon(decision.decision_type)" />
              <span>{{ decisionTypeLabels[decision.decision_type] }}</span>
            </div>
            <div class="status-badge" :class="`status-${decision.status}`">
              {{ decisionStatusLabels[decision.status] }}
            </div>
          </div>

          <!-- Card Body -->
          <div class="card-body">
            <h3 class="decision-title">{{ decision.title }}</h3>
            <p class="decision-desc">{{ decision.description || decision.recommendation }}</p>

            <!-- Confidence Bar -->
            <div class="confidence-section">
              <div class="confidence-header">
                <span class="confidence-label">置信度</span>
                <span class="confidence-value">{{ getConfidencePercent(decision.confidence) }}</span>
              </div>
              <div class="confidence-bar">
                <div class="confidence-fill" :style="{ width: getConfidencePercent(decision.confidence) }"></div>
              </div>
            </div>

            <!-- Priority & Meta -->
            <div class="card-meta">
              <div class="priority-badge" :class="`priority-${decision.priority}`">
                {{ priorityLabels[decision.priority] }}优先级
              </div>
              <div class="meta-info">
                <span v-if="decision.farm_name">{{ decision.farm_name }}</span>
                <span>{{ formatDate(decision.created_at, 'MM-DD HH:mm') }}</span>
              </div>
            </div>
          </div>

          <!-- Card Footer -->
          <div class="card-footer">
            <template v-if="decision.status === 'pending'">
              <button class="action-btn action-execute" @click="handleExecute(decision)" :disabled="decision._executing">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <polyline points="20 6 9 17 4 12"/>
                </svg>
                执行
              </button>
              <button class="action-btn action-dismiss" @click="handleDismiss(decision)">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <line x1="18" y1="6" x2="6" y2="18"/>
                  <line x1="6" y1="6" x2="18" y2="18"/>
                </svg>
                忽略
              </button>
            </template>
            <button class="action-btn action-detail" @click="showDetail(decision)">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <circle cx="12" cy="12" r="10"/>
                <line x1="12" y1="16" x2="12" y2="12"/>
                <line x1="12" y1="8" x2="12.01" y2="8"/>
              </svg>
              详情
            </button>
          </div>
        </div>
      </template>

      <!-- Empty State -->
      <div v-else-if="!loading" class="empty-state">
        <div class="empty-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
            <path d="M12 2L2 7l10 5 10-5-10-5z"/>
            <path d="M2 17l10 5 10-5"/>
            <path d="M2 12l10 5 10-5"/>
          </svg>
        </div>
        <h3>暂无AI决策</h3>
        <p>点击"生成决策"按钮，系统将根据当前环境数据为您生成智能建议</p>
      </div>
    </div>

    <!-- Pagination -->
    <div class="pagination-wrapper" v-if="total > 0">
      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :total="total"
        :page-sizes="[12, 24, 48]"
        layout="total, sizes, prev, pager, next"
        @size-change="fetchDecisions"
        @current-change="fetchDecisions"
      />
    </div>

    <!-- Detail Dialog -->
    <el-dialog
      v-model="detailVisible"
      width="700px"
      :show-close="false"
      class="decision-dialog"
    >
      <template #header>
        <div class="dialog-header" v-if="currentDecision">
          <div class="dialog-type-badge" :style="{ background: getDecisionTypeColor(currentDecision.decision_type) }">
            {{ decisionTypeLabels[currentDecision.decision_type] }}
          </div>
          <h3>{{ currentDecision.title }}</h3>
          <button class="dialog-close" @click="detailVisible = false">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="18" y1="6" x2="6" y2="18"/>
              <line x1="6" y1="6" x2="18" y2="18"/>
            </svg>
          </button>
        </div>
      </template>

      <div class="dialog-body" v-if="currentDecision">
        <!-- Status & Priority -->
        <div class="detail-section">
          <div class="detail-tags">
            <span class="detail-tag" :class="`status-${currentDecision.status}`">
              {{ decisionStatusLabels[currentDecision.status] }}
            </span>
            <span class="detail-tag priority" :class="`priority-${currentDecision.priority}`">
              {{ priorityLabels[currentDecision.priority] }}优先级
            </span>
            <span class="detail-tag confidence">
              置信度 {{ getConfidencePercent(currentDecision.confidence) }}
            </span>
          </div>
        </div>

        <!-- Recommendation -->
        <div class="detail-section">
          <h4>决策建议</h4>
          <p class="recommendation-text">{{ currentDecision.recommendation }}</p>
        </div>

        <!-- Description -->
        <div class="detail-section" v-if="currentDecision.description">
          <h4>详细描述</h4>
          <p>{{ currentDecision.description }}</p>
        </div>

        <!-- Input Data -->
        <div class="detail-section" v-if="currentDecision.input_data && Object.keys(currentDecision.input_data).length">
          <h4>输入数据</h4>
          <div class="input-data-grid">
            <div
              v-for="(value, key) in currentDecision.input_data"
              :key="key"
              class="input-data-item"
            >
              <span class="input-label">{{ getInputLabel(key as string) }}</span>
              <span class="input-value">{{ formatInputValue(key as string, value) }}</span>
            </div>
          </div>
        </div>

        <!-- Action Params -->
        <div class="detail-section" v-if="currentDecision.action_params">
          <h4>执行参数</h4>
          <pre class="action-params">{{ JSON.stringify(currentDecision.action_params, null, 2) }}</pre>
        </div>

        <!-- Meta Info -->
        <div class="detail-section">
          <h4>元数据</h4>
          <div class="meta-grid">
            <div class="meta-item" v-if="currentDecision.farm_name">
              <span class="meta-label">农场</span>
              <span class="meta-value">{{ currentDecision.farm_name }}</span>
            </div>
            <div class="meta-item" v-if="currentDecision.crop_name">
              <span class="meta-label">作物</span>
              <span class="meta-value">{{ currentDecision.crop_name }}</span>
            </div>
            <div class="meta-item">
              <span class="meta-label">创建时间</span>
              <span class="meta-value">{{ formatDate(currentDecision.created_at, 'YYYY-MM-DD HH:mm:ss') }}</span>
            </div>
            <div class="meta-item" v-if="currentDecision.valid_until">
              <span class="meta-label">有效期至</span>
              <span class="meta-value">{{ formatDate(currentDecision.valid_until, 'YYYY-MM-DD HH:mm:ss') }}</span>
            </div>
            <div class="meta-item" v-if="currentDecision.executed_at">
              <span class="meta-label">执行时间</span>
              <span class="meta-value">{{ formatDate(currentDecision.executed_at, 'YYYY-MM-DD HH:mm:ss') }}</span>
            </div>
            <div class="meta-item" v-if="currentDecision.execution_result">
              <span class="meta-label">执行结果</span>
              <span class="meta-value">{{ currentDecision.execution_result }}</span>
            </div>
          </div>
        </div>
      </div>

      <template #footer>
        <div class="dialog-footer">
          <button class="btn btn-secondary" @click="detailVisible = false">关闭</button>
          <button
            v-if="currentDecision?.status === 'pending'"
            class="btn btn-primary"
            @click="handleExecuteFromDetail"
          >
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="20 6 9 17 4 12"/>
            </svg>
            执行决策
          </button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed, h } from 'vue'
import { ElMessage, ElMessageBox, ElNotification } from 'element-plus'
import {
  aiDecisionApi,
  decisionTypeLabels,
  decisionStatusLabels,
  priorityLabels,
  getDecisionTypeColor,
  getDecisionStatusType,
  getPriorityType,
  getConfidencePercent,
  type AIDecisionWithDetails,
  type AIDecisionStats,
  type DecisionType,
  type DecisionStatus,
} from '@/api/ai'
import { useFarmStore } from '@/stores'
import { formatDate } from '@/utils'

const farmStore = useFarmStore()
const farms = computed(() => farmStore.farms)

// Filters
const filters = reactive({
  farm_id: undefined as number | undefined,
  decision_type: undefined as DecisionType | undefined,
  status: undefined as DecisionStatus | undefined,
  priority: undefined as number | undefined,
})

// Pagination
const currentPage = ref(1)
const pageSize = ref(12)
const total = ref(0)

// Data
const loading = ref(false)
const generating = ref(false)
const decisions = ref<AIDecisionWithDetails[]>([])
const stats = ref<AIDecisionStats>({
  total: 0,
  pending: 0,
  executed: 0,
  dismissed: 0,
  expired: 0,
  by_type: {},
  by_priority: {},
})

// Detail dialog
const detailVisible = ref(false)
const currentDecision = ref<AIDecisionWithDetails | null>(null)

// Input labels
const inputLabels: Record<string, string> = {
  temperature: '温度',
  humidity: '湿度',
  soil_moisture: '土壤湿度',
  soil_ph: '土壤pH',
  light_intensity: '光照强度',
  co2: 'CO2',
}

function getInputLabel(key: string): string {
  return inputLabels[key] || key
}

function formatInputValue(key: string, value: any): string {
  if (value === null || value === undefined) return '-'
  const units: Record<string, string> = {
    temperature: '°C',
    humidity: '%',
    soil_moisture: '%',
    soil_ph: '',
    light_intensity: 'Lux',
    co2: 'ppm',
  }
  return `${value}${units[key] || ''}`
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

function filterByStatus(status: DecisionStatus | undefined) {
  filters.status = status
  currentPage.value = 1
  fetchDecisions()
}

async function fetchDecisions() {
  loading.value = true
  try {
    const response = await aiDecisionApi.getList({
      skip: (currentPage.value - 1) * pageSize.value,
      limit: pageSize.value,
      ...filters,
    })
    decisions.value = response.items
    total.value = response.total
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '获取决策列表失败')
  } finally {
    loading.value = false
  }
}

async function fetchStats() {
  try {
    stats.value = await aiDecisionApi.getStats(filters.farm_id)
  } catch (error) {
    console.error('Failed to fetch stats:', error)
  }
}

async function handleGenerate() {
  generating.value = true
  try {
    const response = await aiDecisionApi.generate({
      farm_id: filters.farm_id,
      force_regenerate: false,
    })

    if (response.generated_count > 0) {
      ElNotification({
        title: '决策生成成功',
        message: `已生成 ${response.generated_count} 条新决策`,
        type: 'success',
        position: 'top-right',
      })
      fetchDecisions()
      fetchStats()
    } else {
      ElMessage.info('暂无新的决策需要生成')
    }
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '生成决策失败')
  } finally {
    generating.value = false
  }
}

async function handleExecute(decision: AIDecisionWithDetails) {
  try {
    await ElMessageBox.confirm(
      '确定要执行此决策吗？执行后将记录执行结果。',
      '确认执行',
      { type: 'warning' }
    )

    decision._executing = true
    await aiDecisionApi.execute(decision.id)
    ElMessage.success('决策已执行')
    fetchDecisions()
    fetchStats()
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || '执行失败')
    }
  } finally {
    decision._executing = false
  }
}

async function handleDismiss(decision: AIDecisionWithDetails) {
  try {
    await ElMessageBox.confirm(
      '确定要忽略此决策吗？',
      '确认忽略',
      { type: 'warning' }
    )

    await aiDecisionApi.dismiss(decision.id)
    ElMessage.success('决策已忽略')
    fetchDecisions()
    fetchStats()
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || '操作失败')
    }
  }
}

function showDetail(decision: AIDecisionWithDetails) {
  currentDecision.value = decision
  detailVisible.value = true
}

async function handleExecuteFromDetail() {
  if (!currentDecision.value) return

  try {
    await aiDecisionApi.execute(currentDecision.value.id)
    ElMessage.success('决策已执行')
    detailVisible.value = false
    fetchDecisions()
    fetchStats()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '执行失败')
  }
}

function resetFilters() {
  filters.farm_id = undefined
  filters.decision_type = undefined
  filters.status = undefined
  filters.priority = undefined
  currentPage.value = 1
  fetchDecisions()
  fetchStats()
}

onMounted(async () => {
  await farmStore.fetchFarms()
  fetchDecisions()
  fetchStats()
})
</script>

<style scoped lang="scss">
@import '@/assets/styles/variables';

.ai-decision-page {
  padding-bottom: $space-8;
}

// ==================== Page Header ====================

.page-header {
  background: $gradient-nature;
  border-radius: $radius-2xl;
  padding: $space-8;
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
    background: url("data:image/svg+xml,%3Csvg width='100' height='100' viewBox='0 0 100 100' xmlns='http://www.w3.org/2000/svg'%3E%3Cpath d='M11 18c3.866 0 7-3.134 7-7s-3.134-7-7-7-7 3.134-7 7 3.134 7 7 7zm48 25c3.866 0 7-3.134 7-7s-3.134-7-7-7-7 3.134-7 7 3.134 7 7 7zm-43-7c1.657 0 3-1.343 3-3s-1.343-3-3-3-3 1.343-3 3 1.343 3 3 3zm63 31c1.657 0 3-1.343 3-3s-1.343-3-3-3-3 1.343-3 3 1.343 3 3 3zM34 90c1.657 0 3-1.343 3-3s-1.343-3-3-3-3 1.343-3 3 1.343 3 3 3zm56-76c1.657 0 3-1.343 3-3s-1.343-3-3-3-3 1.343-3 3 1.343 3 3 3zM12 86c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm28-65c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm23-11c2.76 0 5-2.24 5-5s-2.24-5-5-5-5 2.24-5 5 2.24 5 5 5zm-6 60c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm29 22c2.76 0 5-2.24 5-5s-2.24-5-5-5-5 2.24-5 5 2.24 5 5 5zM32 63c2.76 0 5-2.24 5-5s-2.24-5-5-5-5 2.24-5 5 2.24 5 5 5zm57-13c2.76 0 5-2.24 5-5s-2.24-5-5-5-5 2.24-5 5 2.24 5 5 5zm-9-21c1.105 0 2-.895 2-2s-.895-2-2-2-2 .895-2 2 .895 2 2 2zM60 91c1.105 0 2-.895 2-2s-.895-2-2-2-2 .895-2 2 .895 2 2 2zM35 41c1.105 0 2-.895 2-2s-.895-2-2-2-2 .895-2 2 .895 2 2 2z' fill='%23ffffff' fill-opacity='0.05' fill-rule='evenodd'/%3E%3C/svg%3E");
    opacity: 0.5;
  }
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  position: relative;
  z-index: 1;
}

.header-title {
  display: flex;
  align-items: center;
  gap: $space-4;

  h1 {
    font-family: $font-display;
    font-size: $text-3xl;
    font-weight: $font-bold;
    color: #fff;
    margin: 0;
  }
}

.title-icon-wrapper {
  width: 56px;
  height: 56px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: $radius-xl;
  display: flex;
  align-items: center;
  justify-content: center;

  svg {
    width: 32px;
    height: 32px;
    color: #fff;
  }
}

.header-subtitle {
  color: rgba(255, 255, 255, 0.8);
  font-size: $text-sm;
  margin: $space-1 0 0 0;
}

.generate-btn {
  display: flex;
  align-items: center;
  gap: $space-2;
  padding: $space-3 $space-6;
  background: #fff;
  color: $color-primary-600;
  border: none;
  border-radius: $radius-lg;
  font-size: $text-base;
  font-weight: $font-semibold;
  cursor: pointer;
  transition: all $transition-fast;

  svg {
    width: 20px;
    height: 20px;
  }

  &:hover:not(:disabled) {
    transform: translateY(-2px);
    box-shadow: $shadow-lg;
  }

  &:disabled {
    opacity: 0.7;
    cursor: not-allowed;
  }

  .spinning {
    animation: spin 1s linear infinite;
  }
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

// ==================== Stats Section ====================

.stats-section {
  margin-bottom: $space-6;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: $space-4;

  @media (max-width: 1024px) {
    grid-template-columns: repeat(2, 1fr);
  }

  @media (max-width: 640px) {
    grid-template-columns: 1fr;
  }
}

.stat-card {
  background: #fff;
  border-radius: $radius-xl;
  padding: $space-5;
  display: flex;
  align-items: center;
  gap: $space-4;
  box-shadow: $shadow-md;
  cursor: pointer;
  transition: all $transition-fast;
  position: relative;
  overflow: hidden;

  &:hover {
    transform: translateY(-2px);
    box-shadow: $shadow-lg;
  }

  &.active {
    box-shadow: $shadow-glow;
    border: 2px solid $color-primary-400;
  }

  .stat-icon {
    width: 48px;
    height: 48px;
    border-radius: $radius-lg;
    display: flex;
    align-items: center;
    justify-content: center;

    svg {
      width: 24px;
      height: 24px;
    }
  }

  .stat-content {
    display: flex;
    flex-direction: column;
  }

  .stat-value {
    font-family: $font-display;
    font-size: $text-2xl;
    font-weight: $font-bold;
    line-height: 1;
  }

  .stat-label {
    font-size: $text-sm;
    color: $color-neutral-500;
    margin-top: $space-1;
  }

  .stat-indicator {
    position: absolute;
    top: $space-3;
    right: $space-3;
    width: 8px;
    height: 8px;
    background: $color-danger;
    border-radius: $radius-full;
    animation: pulse-glow 2s ease-in-out infinite;
  }
}

.stat-pending {
  .stat-icon {
    background: $color-warning-light;
    color: darken($color-warning, 20%);
  }
  .stat-value { color: darken($color-warning, 20%); }
}

.stat-executed {
  .stat-icon {
    background: $color-success-light;
    color: $color-success;
  }
  .stat-value { color: $color-success; }
}

.stat-dismissed {
  .stat-icon {
    background: $color-neutral-100;
    color: $color-neutral-600;
  }
  .stat-value { color: $color-neutral-600; }
}

.stat-total {
  .stat-icon {
    background: $color-primary-100;
    color: $color-primary-600;
  }
  .stat-value { color: $color-primary-600; }
}

// ==================== Filter Bar ====================

.filter-bar {
  background: #fff;
  border-radius: $radius-xl;
  padding: $space-4 $space-6;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: $shadow-sm;
  margin-bottom: $space-6;
  flex-wrap: wrap;
  gap: $space-4;
}

.filter-group {
  display: flex;
  gap: $space-4;
  flex-wrap: wrap;
}

.filter-item {
  display: flex;
  align-items: center;
  gap: $space-2;

  label {
    font-size: $text-sm;
    color: $color-neutral-600;
    font-weight: $font-medium;
  }
}

.filter-select {
  padding: $space-2 $space-3;
  border: 1px solid $color-neutral-200;
  border-radius: $radius-md;
  font-size: $text-sm;
  color: $color-neutral-700;
  background: #fff;
  min-width: 140px;
  cursor: pointer;
  transition: all $transition-fast;

  &:hover {
    border-color: $color-primary-300;
  }

  &:focus {
    outline: none;
    border-color: $color-primary-400;
    box-shadow: 0 0 0 3px rgba($color-primary-400, 0.1);
  }
}

.filter-actions {
  display: flex;
  gap: $space-2;
}

.btn {
  display: inline-flex;
  align-items: center;
  gap: $space-2;
  padding: $space-2 $space-4;
  border-radius: $radius-md;
  font-size: $text-sm;
  font-weight: $font-medium;
  cursor: pointer;
  transition: all $transition-fast;
  border: none;

  svg {
    width: 16px;
    height: 16px;
  }

  &.btn-primary {
    background: $color-primary-500;
    color: #fff;

    &:hover {
      background: $color-primary-600;
    }
  }

  &.btn-secondary {
    background: $color-neutral-100;
    color: $color-neutral-600;

    &:hover {
      background: $color-neutral-200;
    }
  }
}

// ==================== Decision Cards Grid ====================

.decisions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: $space-5;
  min-height: 300px;
  margin-bottom: $space-6;
}

.decision-card {
  background: #fff;
  border-radius: $radius-xl;
  box-shadow: $shadow-md;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  transition: all $transition-base;
  animation: slide-up 0.3s ease-out forwards;
  opacity: 0;

  &:hover {
    transform: translateY(-4px);
    box-shadow: $shadow-xl;
  }

  &.decision-pending {
    border-left: 4px solid $color-warning;
  }

  &.decision-executed {
    border-left: 4px solid $color-success;
  }

  &.decision-dismissed {
    border-left: 4px solid $color-neutral-400;
  }
}

.card-header {
  padding: $space-4 $space-5;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid $color-neutral-100;
}

.type-badge {
  display: inline-flex;
  align-items: center;
  gap: $space-2;
  padding: $space-1 $space-3;
  border-radius: $radius-full;
  font-size: $text-xs;
  font-weight: $font-semibold;
  color: #fff;

  svg {
    width: 14px;
    height: 14px;
  }
}

.status-badge {
  padding: $space-1 $space-3;
  border-radius: $radius-full;
  font-size: $text-xs;
  font-weight: $font-medium;

  &.status-pending {
    background: $color-warning-light;
    color: darken($color-warning, 20%);
  }

  &.status-executed {
    background: $color-success-light;
    color: $color-success;
  }

  &.status-dismissed {
    background: $color-neutral-100;
    color: $color-neutral-600;
  }

  &.status-expired {
    background: $color-neutral-100;
    color: $color-neutral-500;
  }
}

.card-body {
  padding: $space-5;
  flex: 1;
  display: flex;
  flex-direction: column;
}

.decision-title {
  font-family: $font-display;
  font-size: $text-lg;
  font-weight: $font-semibold;
  color: $color-neutral-800;
  margin: 0 0 $space-2 0;
  line-height: $leading-tight;
}

.decision-desc {
  font-size: $text-sm;
  color: $color-neutral-600;
  line-height: $leading-relaxed;
  margin: 0 0 $space-4 0;
  flex: 1;
  @include truncate(3);
}

.confidence-section {
  margin-bottom: $space-4;
}

.confidence-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: $space-2;
}

.confidence-label {
  font-size: $text-xs;
  color: $color-neutral-500;
}

.confidence-value {
  font-size: $text-xs;
  font-weight: $font-semibold;
  color: $color-primary-600;
}

.confidence-bar {
  height: 6px;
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

.card-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.priority-badge {
  padding: $space-1 $space-3;
  border-radius: $radius-full;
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

.meta-info {
  display: flex;
  gap: $space-3;
  font-size: $text-xs;
  color: $color-neutral-400;
}

.card-footer {
  padding: $space-4 $space-5;
  border-top: 1px solid $color-neutral-100;
  display: flex;
  gap: $space-2;
}

.action-btn {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: $space-1;
  padding: $space-2;
  border: 1px solid $color-neutral-200;
  border-radius: $radius-md;
  background: #fff;
  font-size: $text-sm;
  font-weight: $font-medium;
  cursor: pointer;
  transition: all $transition-fast;

  svg {
    width: 16px;
    height: 16px;
  }

  &.action-execute {
    border-color: $color-success;
    color: $color-success;

    &:hover {
      background: $color-success;
      color: #fff;
    }
  }

  &.action-dismiss {
    border-color: $color-neutral-400;
    color: $color-neutral-600;

    &:hover {
      background: $color-neutral-200;
    }
  }

  &.action-detail {
    border-color: $color-primary-300;
    color: $color-primary-600;

    &:hover {
      background: $color-primary-50;
    }
  }
}

// ==================== Empty State ====================

.empty-state {
  grid-column: 1 / -1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: $space-16;
  text-align: center;

  .empty-icon {
    width: 80px;
    height: 80px;
    margin-bottom: $space-4;
    color: $color-neutral-300;

    svg {
      width: 100%;
      height: 100%;
    }
  }

  h3 {
    font-family: $font-display;
    font-size: $text-xl;
    color: $color-neutral-700;
    margin: 0 0 $space-2 0;
  }

  p {
    font-size: $text-base;
    color: $color-neutral-500;
    margin: 0;
    max-width: 400px;
  }
}

// ==================== Pagination ====================

.pagination-wrapper {
  display: flex;
  justify-content: flex-end;
}

// ==================== Dialog ====================

.decision-dialog {
  :deep(.el-dialog) {
    border-radius: $radius-xl;
    overflow: hidden;
  }

  :deep(.el-dialog__header) {
    padding: 0;
    margin: 0;
  }

  :deep(.el-dialog__body) {
    padding: 0;
  }

  :deep(.el-dialog__footer) {
    padding: 0;
  }
}

.dialog-header {
  padding: $space-6;
  background: $gradient-primary;
  display: flex;
  align-items: center;
  gap: $space-4;
  position: relative;

  h3 {
    font-family: $font-display;
    font-size: $text-xl;
    color: #fff;
    margin: 0;
    flex: 1;
  }
}

.dialog-type-badge {
  padding: $space-1 $space-3;
  border-radius: $radius-full;
  font-size: $text-xs;
  font-weight: $font-semibold;
  color: #fff;
}

.dialog-close {
  position: absolute;
  top: $space-4;
  right: $space-4;
  width: 32px;
  height: 32px;
  border: none;
  background: rgba(255, 255, 255, 0.2);
  border-radius: $radius-full;
  color: #fff;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all $transition-fast;

  svg {
    width: 18px;
    height: 18px;
  }

  &:hover {
    background: rgba(255, 255, 255, 0.3);
  }
}

.dialog-body {
  padding: $space-6;
  max-height: 60vh;
  overflow-y: auto;
  @include custom-scrollbar;
}

.detail-section {
  margin-bottom: $space-6;

  &:last-child {
    margin-bottom: 0;
  }

  h4 {
    font-family: $font-display;
    font-size: $text-base;
    font-weight: $font-semibold;
    color: $color-neutral-800;
    margin: 0 0 $space-3 0;
  }

  p {
    font-size: $text-sm;
    color: $color-neutral-600;
    line-height: $leading-relaxed;
    margin: 0;
  }
}

.detail-tags {
  display: flex;
  flex-wrap: wrap;
  gap: $space-2;
}

.detail-tag {
  padding: $space-1 $space-3;
  border-radius: $radius-full;
  font-size: $text-xs;
  font-weight: $font-medium;

  &.status-pending {
    background: $color-warning-light;
    color: darken($color-warning, 20%);
  }

  &.status-executed {
    background: $color-success-light;
    color: $color-success;
  }

  &.status-dismissed {
    background: $color-neutral-100;
    color: $color-neutral-600;
  }

  &.priority {
    background: $color-info-light;
    color: $color-info;
  }

  &.confidence {
    background: $color-primary-100;
    color: $color-primary-600;
  }
}

.recommendation-text {
  font-size: $text-base;
  color: $color-neutral-700;
  line-height: $leading-relaxed;
  padding: $space-4;
  background: $color-primary-50;
  border-radius: $radius-lg;
  border-left: 3px solid $color-primary-400;
}

.input-data-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: $space-3;
}

.input-data-item {
  display: flex;
  flex-direction: column;
  padding: $space-3;
  background: $color-neutral-50;
  border-radius: $radius-md;
}

.input-label {
  font-size: $text-xs;
  color: $color-neutral-500;
  margin-bottom: $space-1;
}

.input-value {
  font-size: $text-base;
  font-weight: $font-semibold;
  color: $color-neutral-800;
}

.action-params {
  background: $color-neutral-900;
  color: $color-accent-400;
  padding: $space-4;
  border-radius: $radius-lg;
  font-family: $font-mono;
  font-size: $text-xs;
  overflow-x: auto;
  margin: 0;
}

.meta-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: $space-3;
}

.meta-item {
  display: flex;
  flex-direction: column;
  padding: $space-3;
  background: $color-neutral-50;
  border-radius: $radius-md;
}

.meta-label {
  font-size: $text-xs;
  color: $color-neutral-500;
  margin-bottom: $space-1;
}

.meta-value {
  font-size: $text-sm;
  color: $color-neutral-800;
}

.dialog-footer {
  padding: $space-4 $space-6;
  border-top: 1px solid $color-neutral-100;
  display: flex;
  justify-content: flex-end;
  gap: $space-3;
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
