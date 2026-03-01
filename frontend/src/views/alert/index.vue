<template>
  <div class="alert-list">
    <!-- Filters -->
    <el-card shadow="never" class="filter-card">
      <el-form :inline="true" :model="filters">
        <el-form-item label="农场">
          <el-select v-model="filters.farm_id" placeholder="选择农场" clearable>
            <el-option v-for="farm in farms" :key="farm.id" :label="farm.name" :value="farm.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="级别">
          <el-select v-model="filters.level" placeholder="选择级别" clearable>
            <el-option label="信息" value="info" />
            <el-option label="警告" value="warning" />
            <el-option label="错误" value="error" />
            <el-option label="严重" value="critical" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="filters.status" placeholder="选择状态" clearable>
            <el-option label="活动中" value="active" />
            <el-option label="已确认" value="acknowledged" />
            <el-option label="已解决" value="resolved" />
            <el-option label="已忽略" value="dismissed" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :icon="Search" @click="fetchData">查询</el-button>
          <el-button :icon="Refresh" @click="fetchData">刷新</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- Stats -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card shadow="hover">
          <el-statistic title="预警总数" :value="stats.total" />
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <el-statistic title="活动中" :value="stats.active" />
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <el-statistic title="警告级别" :value="stats.by_level?.warning || 0" />
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <el-statistic title="严重级别" :value="(stats.by_level?.error || 0) + (stats.by_level?.critical || 0)" />
        </el-card>
      </el-col>
    </el-row>

    <!-- Table -->
    <el-card shadow="hover">
      <el-table :data="tableData" v-loading="loading" stripe>
        <el-table-column prop="title" label="标题" min-width="200" />
        <el-table-column prop="alert_type" label="类型" width="140">
          <template #default="{ row }">
            {{ alertTypeLabels[row.alert_type] || row.alert_type }}
          </template>
        </el-table-column>
        <el-table-column prop="alert_level" label="级别" width="100">
          <template #default="{ row }">
            <el-tag :type="getLevelType(row.alert_level)">
              {{ alertLevelLabels[row.alert_level] }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">
              {{ alertStatusLabels[row.status] }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="trigger_value" label="触发值" width="100">
          <template #default="{ row }">
            {{ row.trigger_value ?? '-' }}
            <span v-if="row.threshold_value"> / {{ row.threshold_value }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="triggered_at" label="触发时间" width="160">
          <template #default="{ row }">
            {{ formatDate(row.triggered_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleDetail(row)">详情</el-button>
            <el-button
              v-if="row.status === 'active'"
              type="warning"
              link
              size="small"
              @click="handleAcknowledge(row)"
            >
              确认
            </el-button>
            <el-button
              v-if="row.status !== 'resolved'"
              type="success"
              link
              size="small"
              @click="handleResolve(row)"
            >
              解决
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[20, 50, 100]"
        layout="total, sizes, prev, pager, next"
        @size-change="fetchData"
        @current-change="fetchData"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-card>

    <!-- Detail Dialog -->
    <el-dialog v-model="detailDialogVisible" title="预警详情" width="600px">
      <el-descriptions :column="2" border v-if="currentAlert">
        <el-descriptions-item label="标题" :span="2">{{ currentAlert.title }}</el-descriptions-item>
        <el-descriptions-item label="类型">{{ alertTypeLabels[currentAlert.alert_type] }}</el-descriptions-item>
        <el-descriptions-item label="级别">
          <el-tag :type="getLevelType(currentAlert.alert_level)">
            {{ alertLevelLabels[currentAlert.alert_level] }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusType(currentAlert.status)">
            {{ alertStatusLabels[currentAlert.status] }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="触发值">{{ currentAlert.trigger_value ?? '-' }}</el-descriptions-item>
        <el-descriptions-item label="阈值">{{ currentAlert.threshold_value ?? '-' }}</el-descriptions-item>
        <el-descriptions-item label="农场">{{ currentAlert.farm_name || '-' }}</el-descriptions-item>
        <el-descriptions-item label="设备">{{ currentAlert.device_name || '-' }}</el-descriptions-item>
        <el-descriptions-item label="触发时间">{{ formatDate(currentAlert.triggered_at) }}</el-descriptions-item>
        <el-descriptions-item label="确认时间">{{ currentAlert.acknowledged_at ? formatDate(currentAlert.acknowledged_at) : '-' }}</el-descriptions-item>
        <el-descriptions-item label="解决时间">{{ currentAlert.resolved_at ? formatDate(currentAlert.resolved_at) : '-' }}</el-descriptions-item>
        <el-descriptions-item label="消息" :span="2">{{ currentAlert.message }}</el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">{{ currentAlert.notes || '-' }}</el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button @click="detailDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { Search, Refresh } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import {
  alertApi,
  alertLevelLabels,
  alertStatusLabels,
  alertTypeLabels,
  type AlertWithDetails,
} from '@/api'
import { useFarmStore } from '@/stores'
import { formatDate } from '@/utils'

const farmStore = useFarmStore()

const loading = ref(false)
const tableData = ref<AlertWithDetails[]>([])
const farms = ref<any[]>([])
const detailDialogVisible = ref(false)
const currentAlert = ref<AlertWithDetails | null>(null)

const filters = reactive({
  farm_id: undefined as number | undefined,
  level: undefined as string | undefined,
  status: undefined as string | undefined,
})

const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0,
})

const stats = ref({
  total: 0,
  active: 0,
  by_level: {} as Record<string, number>,
  by_type: {} as Record<string, number>,
})

function getLevelType(level: string) {
  const types: Record<string, any> = {
    info: 'info',
    warning: 'warning',
    error: 'danger',
    critical: 'danger',
  }
  return types[level] || 'info'
}

function getStatusType(status: string) {
  const types: Record<string, any> = {
    active: 'danger',
    acknowledged: 'warning',
    resolved: 'success',
    dismissed: 'info',
  }
  return types[status] || 'info'
}

async function fetchData() {
  loading.value = true
  try {
    const params: any = {
      skip: (pagination.page - 1) * pagination.pageSize,
      limit: pagination.pageSize,
    }
    if (filters.farm_id) params.farm_id = filters.farm_id
    if (filters.level) params.level = filters.level
    if (filters.status) params.status = filters.status

    const response = await alertApi.getAlerts(params)
    tableData.value = response.items
    pagination.total = response.total

    stats.value = await alertApi.getAlertStats()
  } catch (error) {
    console.error('Failed to fetch alerts:', error)
  } finally {
    loading.value = false
  }
}

async function handleDetail(row: AlertWithDetails) {
  try {
    currentAlert.value = await alertApi.getAlert(row.id)
    detailDialogVisible.value = true
  } catch (error) {
    ElMessage.error('获取详情失败')
  }
}

async function handleAcknowledge(row: AlertWithDetails) {
  try {
    await alertApi.acknowledgeAlert(row.id)
    ElMessage.success('已确认')
    fetchData()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '操作失败')
  }
}

async function handleResolve(row: AlertWithDetails) {
  try {
    await alertApi.resolveAlert(row.id)
    ElMessage.success('已解决')
    fetchData()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '操作失败')
  }
}

onMounted(() => {
  farms.value = farmStore.farms
  fetchData()
})
</script>

<style scoped lang="scss">
.alert-list {
  .filter-card {
    margin-bottom: 20px;
  }

  .stats-row {
    margin-bottom: 20px;
  }
}
</style>
