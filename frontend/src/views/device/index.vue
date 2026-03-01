<template>
  <div class="device-list page-container">
    <!-- Page Header -->
    <div class="page-header animate-fade-in">
      <div class="header-content">
        <div class="header-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <rect x="4" y="4" width="16" height="16" rx="2" ry="2"/>
            <rect x="9" y="9" width="6" height="6"/>
            <line x1="9" y1="1" x2="9" y2="4"/>
            <line x1="15" y1="1" x2="15" y2="4"/>
            <line x1="9" y1="20" x2="9" y2="23"/>
            <line x1="15" y1="20" x2="15" y2="23"/>
          </svg>
        </div>
        <div class="header-text">
          <h1>设备管理</h1>
          <p>管理和监控所有物联网设备</p>
        </div>
      </div>
      <button class="action-btn primary" @click="handleAdd">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <line x1="12" y1="5" x2="12" y2="19"/>
          <line x1="5" y1="12" x2="19" y2="12"/>
        </svg>
        <span>新增设备</span>
      </button>
    </div>

    <!-- Statistics Cards -->
    <div class="stats-grid animate-slide-up stagger-1">
      <div class="stat-card">
        <div class="stat-icon total">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <rect x="4" y="4" width="16" height="16" rx="2" ry="2"/>
            <rect x="9" y="9" width="6" height="6"/>
          </svg>
        </div>
        <div class="stat-info">
          <span class="stat-value">{{ stats.total }}</span>
          <span class="stat-label">设备总数</span>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon online">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>
            <polyline points="22 4 12 14.01 9 11.01"/>
          </svg>
        </div>
        <div class="stat-info">
          <span class="stat-value">{{ stats.online }}</span>
          <span class="stat-label">在线设备</span>
        </div>
        <div class="stat-badge online" v-if="stats.online > 0">
          <span class="dot"></span>
          正常运行
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon offline">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="10"/>
            <line x1="4.93" y1="4.93" x2="19.07" y2="19.07"/>
          </svg>
        </div>
        <div class="stat-info">
          <span class="stat-value">{{ stats.offline }}</span>
          <span class="stat-label">离线设备</span>
        </div>
      </div>

      <div class="stat-card" :class="{ 'has-warning': stats.fault > 0 }">
        <div class="stat-icon fault">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>
            <line x1="12" y1="9" x2="12" y2="13"/>
            <line x1="12" y1="17" x2="12.01" y2="17"/>
          </svg>
        </div>
        <div class="stat-info">
          <span class="stat-value">{{ stats.fault }}</span>
          <span class="stat-label">故障设备</span>
        </div>
        <div class="stat-badge warning" v-if="stats.fault > 0">
          需要关注
        </div>
      </div>
    </div>

    <!-- Filters Card -->
    <div class="filters-card card-hover-lift animate-slide-up stagger-2">
      <div class="filters-content">
        <div class="filter-group">
          <label class="filter-label">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>
              <polyline points="9 22 9 12 15 12 15 22"/>
            </svg>
            农场
          </label>
          <el-select v-model="filters.farm_id" placeholder="全部农场" clearable class="filter-select">
            <el-option v-for="farm in farms" :key="farm.id" :label="farm.name" :value="farm.id" />
          </el-select>
        </div>

        <div class="filter-group">
          <label class="filter-label">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <rect x="4" y="4" width="16" height="16" rx="2" ry="2"/>
              <rect x="9" y="9" width="6" height="6"/>
            </svg>
            设备类型
          </label>
          <el-select v-model="filters.device_type" placeholder="全部类型" clearable class="filter-select">
            <el-option label="温度传感器" value="temperature" />
            <el-option label="湿度传感器" value="humidity" />
            <el-option label="土壤湿度传感器" value="soil_moisture" />
            <el-option label="土壤PH传感器" value="soil_ph" />
            <el-option label="光照传感器" value="light" />
            <el-option label="CO2传感器" value="co2" />
            <el-option label="风速传感器" value="wind_speed" />
            <el-option label="雨量传感器" value="rainfall" />
            <el-option label="灌溉设备" value="irrigation" />
            <el-option label="通风设备" value="ventilation" />
            <el-option label="补光设备" value="lighting" />
            <el-option label="加温设备" value="heating" />
            <el-option label="降温设备" value="cooling" />
            <el-option label="施肥设备" value="fertilization" />
          </el-select>
        </div>

        <div class="filter-group">
          <label class="filter-label">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="10"/>
              <path d="M8 12h8"/>
            </svg>
            状态
          </label>
          <el-select v-model="filters.status" placeholder="全部状态" clearable class="filter-select">
            <el-option label="在线" value="online" />
            <el-option label="离线" value="offline" />
            <el-option label="故障" value="fault" />
            <el-option label="维护中" value="maintenance" />
          </el-select>
        </div>

        <div class="filter-actions">
          <button class="btn-search" @click="fetchData">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="11" cy="11" r="8"/>
              <path d="M21 21l-4.35-4.35"/>
            </svg>
            查询
          </button>
          <button class="btn-reset" @click="resetFilters">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/>
              <path d="M3 3v5h5"/>
            </svg>
            重置
          </button>
        </div>
      </div>
    </div>

    <!-- Table Card -->
    <div class="table-card card-hover-lift animate-slide-up stagger-3">
      <el-table
        :data="tableData"
        v-loading="loading"
        class="custom-table"
      >
        <el-table-column prop="code" label="设备编号" width="120" />
        <el-table-column prop="name" label="设备名称" min-width="150">
          <template #default="{ row }">
            <div class="device-name-cell">
              <div class="device-type-icon" :class="`type-${row.device_type}`">
                <component :is="getDeviceIcon(row.device_type)" />
              </div>
              <span>{{ row.name }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="device_type" label="设备类型" width="140">
          <template #default="{ row }">
            <span class="type-badge">{{ deviceTypeLabels[row.device_type] }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <div class="status-cell" :class="`status-${row.status}`">
              <span class="status-indicator"></span>
              <span>{{ deviceStatusLabels[row.status] }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="mode" label="模式" width="100">
          <template #default="{ row }">
            <span class="mode-badge" :class="`mode-${row.mode}`">
              {{ deviceModeLabels[row.mode] }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="current_value" label="当前值" width="120">
          <template #default="{ row }">
            <span v-if="row.current_value !== null" class="value-cell">
              {{ row.current_value }} <small>{{ row.unit || '' }}</small>
            </span>
            <span v-else class="empty-value">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="farm" label="所属农场" width="150">
          <template #default="{ row }">
            <div class="farm-cell">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>
                <polyline points="9 22 9 12 15 12 15 22"/>
              </svg>
              {{ getFarmName(row.farm_id) }}
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="last_seen" label="最后通信" width="160">
          <template #default="{ row }">
            <span class="time-cell">
              {{ row.last_seen ? formatDate(row.last_seen, 'MM-DD HH:mm') : '-' }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <div class="action-buttons">
              <button class="action-btn-small edit" @click="handleEdit(row)">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/>
                  <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/>
                </svg>
                编辑
              </button>
              <button class="action-btn-small delete" @click="handleDelete(row)">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <polyline points="3 6 5 6 21 6"/>
                  <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>
                </svg>
                删除
              </button>
            </div>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :total="pagination.total"
          :page-sizes="[20, 50, 100]"
          layout="total, sizes, prev, pager, next"
          @size-change="fetchData"
          @current-change="fetchData"
        />
      </div>
    </div>

    <!-- Add/Edit Dialog -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="600px"
      destroy-on-close
      class="custom-dialog"
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px" class="device-form">
        <el-form-item label="设备名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入设备名称" />
        </el-form-item>
        <el-form-item label="设备编号" prop="code">
          <el-input v-model="form.code" placeholder="请输入设备编号" />
        </el-form-item>
        <el-form-item label="设备类型" prop="device_type">
          <el-select v-model="form.device_type" placeholder="请选择设备类型" style="width: 100%">
            <el-option label="温度传感器" value="temperature" />
            <el-option label="湿度传感器" value="humidity" />
            <el-option label="土壤湿度传感器" value="soil_moisture" />
            <el-option label="土壤PH传感器" value="soil_ph" />
            <el-option label="光照传感器" value="light" />
            <el-option label="CO2传感器" value="co2" />
            <el-option label="风速传感器" value="wind_speed" />
            <el-option label="雨量传感器" value="rainfall" />
            <el-option label="灌溉设备" value="irrigation" />
            <el-option label="通风设备" value="ventilation" />
            <el-option label="补光设备" value="lighting" />
            <el-option label="加温设备" value="heating" />
            <el-option label="降温设备" value="cooling" />
            <el-option label="施肥设备" value="fertilization" />
          </el-select>
        </el-form-item>
        <el-form-item label="序列号" prop="device_sn">
          <el-input v-model="form.device_sn" placeholder="请输入设备序列号" />
        </el-form-item>
        <el-form-item label="所属农场" prop="farm_id">
          <el-select v-model="form.farm_id" placeholder="请选择农场" style="width: 100%">
            <el-option v-for="farm in farms" :key="farm.id" :label="farm.name" :value="farm.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="安装位置" prop="location">
          <el-input v-model="form.location" placeholder="请输入安装位置" />
        </el-form-item>
        <el-form-item label="制造商">
          <el-input v-model="form.manufacturer" placeholder="请输入制造商" />
        </el-form-item>
        <el-form-item label="型号">
          <el-input v-model="form.model" placeholder="请输入型号" />
        </el-form-item>
        <el-form-item label="数值范围">
          <div class="range-inputs">
            <el-input v-model.number="form.min_value" placeholder="最小值" />
            <span class="separator">-</span>
            <el-input v-model.number="form.max_value" placeholder="最大值" />
          </div>
        </el-form-item>
        <el-form-item label="单位">
          <el-input v-model="form.unit" placeholder="如: °C, %, lux" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.description" type="textarea" :rows="3" placeholder="请输入备注" />
        </el-form-item>
      </el-form>
      <template #footer>
        <div class="dialog-footer">
          <button class="btn-cancel" @click="dialogVisible = false">取消</button>
          <button class="btn-submit" :disabled="submitLoading" @click="handleSubmit">
            {{ submitLoading ? '提交中...' : '确定' }}
          </button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, h } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { deviceApi, deviceTypeLabels, deviceStatusLabels, deviceModeLabels, type Device } from '@/api'
import { useFarmStore } from '@/stores'
import { formatDate } from '@/utils'

const farmStore = useFarmStore()

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const dialogTitle = ref('新增设备')
const formRef = ref<FormInstance>()
const tableData = ref<Device[]>([])
const farms = ref<any[]>([])
const editingId = ref<number | null>(null)

const filters = reactive({
  farm_id: undefined as number | undefined,
  device_type: undefined as string | undefined,
  status: undefined as string | undefined,
})

const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0,
})

const stats = ref({
  total: 0,
  online: 0,
  offline: 0,
  fault: 0,
})

const form = reactive({
  name: '',
  code: '',
  device_type: '',
  device_sn: '',
  farm_id: undefined as number | undefined,
  location: '',
  manufacturer: '',
  model: '',
  min_value: undefined as number | undefined,
  max_value: undefined as number | undefined,
  unit: '',
  description: '',
})

const rules: FormRules = {
  name: [{ required: true, message: '请输入设备名称', trigger: 'blur' }],
  code: [{ required: true, message: '请输入设备编号', trigger: 'blur' }],
  device_type: [{ required: true, message: '请选择设备类型', trigger: 'change' }],
  device_sn: [{ required: true, message: '请输入设备序列号', trigger: 'blur' }],
  farm_id: [{ required: true, message: '请选择农场', trigger: 'change' }],
}

function getDeviceIcon(type: string) {
  const icons: Record<string, any> = {
    temperature: () => h('svg', { viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'stroke-width': '2' }, [
      h('path', { d: 'M14 14.76V3.5a2.5 2.5 0 0 0-5 0v11.26a4.5 4.5 0 1 0 5 0z' })
    ]),
    humidity: () => h('svg', { viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'stroke-width': '2' }, [
      h('path', { d: 'M12 2.69l5.66 5.66a8 8 0 1 1-11.31 0z' })
    ]),
    soil_moisture: () => h('svg', { viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'stroke-width': '2' }, [
      h('path', { d: 'M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z' })
    ]),
    irrigation: () => h('svg', { viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'stroke-width': '2' }, [
      h('path', { d: 'M12 2.69l5.66 5.66a8 8 0 1 1-11.31 0z' })
    ]),
  }
  return icons[type] || icons.temperature
}

function getFarmName(farmId: number) {
  const farm = farms.value.find(f => f.id === farmId)
  return farm?.name || '-'
}

function resetFilters() {
  filters.farm_id = undefined
  filters.device_type = undefined
  filters.status = undefined
  fetchData()
}

async function fetchData() {
  loading.value = true
  try {
    const params: any = {
      skip: (pagination.page - 1) * pagination.pageSize,
      limit: pagination.pageSize,
    }
    if (filters.farm_id) params.farm_id = filters.farm_id
    if (filters.device_type) params.device_type = filters.device_type
    if (filters.status) params.status = filters.status

    const response = await deviceApi.getDevices(params)
    tableData.value = response.items
    pagination.total = response.total

    stats.value = await deviceApi.getDeviceStats(filters.farm_id)
  } catch (error) {
    console.error('Failed to fetch devices:', error)
  } finally {
    loading.value = false
  }
}

function resetForm() {
  form.name = ''
  form.code = ''
  form.device_type = ''
  form.device_sn = ''
  form.farm_id = undefined
  form.location = ''
  form.manufacturer = ''
  form.model = ''
  form.min_value = undefined
  form.max_value = undefined
  form.unit = ''
  form.description = ''
  editingId.value = null
}

function handleAdd() {
  resetForm()
  dialogTitle.value = '新增设备'
  dialogVisible.value = true
}

function handleEdit(row: Device) {
  resetForm()
  dialogTitle.value = '编辑设备'
  editingId.value = row.id

  form.name = row.name
  form.code = row.code
  form.device_type = row.device_type
  form.device_sn = row.device_sn
  form.farm_id = row.farm_id
  form.location = row.location || ''
  form.manufacturer = row.manufacturer || ''
  form.model = row.model || ''
  form.min_value = row.min_value ?? undefined
  form.max_value = row.max_value ?? undefined
  form.unit = row.unit || ''
  form.description = row.description || ''

  dialogVisible.value = true
}

async function handleDelete(row: Device) {
  try {
    await ElMessageBox.confirm(`确定要删除设备 "${row.name}" 吗？`, '提示', {
      type: 'warning',
    })

    await deviceApi.deleteDevice(row.id)
    ElMessage.success('删除成功')
    fetchData()
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || '删除失败')
    }
  }
}

async function handleSubmit() {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (!valid) return

    submitLoading.value = true
    try {
      if (editingId.value) {
        await deviceApi.updateDevice(editingId.value, {
          name: form.name,
          description: form.description,
          location: form.location,
          min_value: form.min_value,
          max_value: form.max_value,
          unit: form.unit,
        })
        ElMessage.success('更新成功')
      } else {
        await deviceApi.createDevice({
          name: form.name,
          code: form.code,
          device_type: form.device_type,
          device_sn: form.device_sn,
          farm_id: form.farm_id!,
          description: form.description,
          location: form.location,
          manufacturer: form.manufacturer,
          model: form.model,
          min_value: form.min_value,
          max_value: form.max_value,
          unit: form.unit,
        })
        ElMessage.success('创建成功')
      }

      dialogVisible.value = false
      fetchData()
    } catch (error: any) {
      ElMessage.error(error.response?.data?.detail || '操作失败')
    } finally {
      submitLoading.value = false
    }
  })
}

onMounted(() => {
  farms.value = farmStore.farms
  fetchData()
})
</script>

<style scoped lang="scss">
@import '@/assets/styles/variables';

.device-list {
  padding-bottom: $space-8;
}

// ==================== Page Header ====================

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: $space-6;
}

.header-content {
  display: flex;
  align-items: center;
  gap: $space-4;
}

.header-icon {
  width: 56px;
  height: 56px;
  background: $gradient-primary;
  border-radius: $radius-xl;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;

  svg {
    width: 28px;
    height: 28px;
  }
}

.header-text {
  h1 {
    font-family: $font-display;
    font-size: $text-2xl;
    font-weight: $font-bold;
    color: $color-neutral-800;
    margin: 0 0 $space-1 0;
  }

  p {
    font-size: $text-sm;
    color: $color-neutral-500;
    margin: 0;
  }
}

.action-btn {
  display: flex;
  align-items: center;
  gap: $space-2;
  padding: $space-3 $space-5;
  border-radius: $radius-lg;
  font-size: $text-sm;
  font-weight: $font-medium;
  cursor: pointer;
  transition: all $transition-fast;

  svg {
    width: 18px;
    height: 18px;
  }

  &.primary {
    background: $gradient-primary;
    border: none;
    color: #fff;

    &:hover {
      transform: translateY(-2px);
      box-shadow: $shadow-glow;
    }
  }
}

// ==================== Statistics ====================

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: $space-5;
  margin-bottom: $space-6;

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
  position: relative;
  transition: all $transition-base;

  &:hover {
    transform: translateY(-4px);
    box-shadow: $shadow-xl;
  }

  &.has-warning {
    border: 1px solid rgba($color-warning, 0.3);
    background: rgba($color-warning, 0.02);
  }
}

.stat-icon {
  width: 52px;
  height: 52px;
  border-radius: $radius-lg;
  display: flex;
  align-items: center;
  justify-content: center;

  svg {
    width: 26px;
    height: 26px;
  }

  &.total {
    background: linear-gradient(135deg, $color-primary-400 0%, $color-primary-600 100%);
    color: #fff;
  }

  &.online {
    background: linear-gradient(135deg, $color-success 0%, darken($color-success, 15%) 100%);
    color: #fff;
  }

  &.offline {
    background: $color-neutral-100;
    color: $color-neutral-500;
  }

  &.fault {
    background: linear-gradient(135deg, $color-warning 0%, darken($color-warning, 15%) 100%);
    color: #fff;
  }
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
}

.stat-label {
  font-size: $text-sm;
  color: $color-neutral-500;
  margin-top: $space-1;
}

.stat-badge {
  position: absolute;
  top: $space-3;
  right: $space-3;
  display: flex;
  align-items: center;
  gap: $space-1;
  padding: $space-1 $space-2;
  border-radius: $radius-full;
  font-size: $text-xs;
  font-weight: $font-medium;

  .dot {
    width: 6px;
    height: 6px;
    border-radius: $radius-full;
  }

  &.online {
    background: $color-success-light;
    color: $color-success;
    .dot { background: $color-success; }
  }

  &.warning {
    background: $color-warning-light;
    color: darken($color-warning, 20%);
  }
}

// ==================== Filters ====================

.filters-card {
  background: #fff;
  border-radius: $radius-xl;
  box-shadow: $shadow-md;
  padding: $space-5;
  margin-bottom: $space-5;
}

.filters-content {
  display: flex;
  align-items: flex-end;
  gap: $space-4;
  flex-wrap: wrap;
}

.filter-group {
  display: flex;
  flex-direction: column;
  gap: $space-2;
  min-width: 160px;
}

.filter-label {
  display: flex;
  align-items: center;
  gap: $space-2;
  font-size: $text-xs;
  font-weight: $font-medium;
  color: $color-neutral-600;
  text-transform: uppercase;
  letter-spacing: 0.5px;

  svg {
    width: 14px;
    height: 14px;
    color: $color-neutral-400;
  }
}

.filter-select {
  width: 100%;

  :deep(.el-input__wrapper) {
    border-radius: $radius-lg;
    box-shadow: 0 0 0 1px $color-neutral-200;
    transition: all $transition-fast;

    &:hover {
      box-shadow: 0 0 0 1px $color-primary-300;
    }

    &.is-focus {
      box-shadow: 0 0 0 2px $color-primary-200 !important;
    }
  }
}

.filter-actions {
  display: flex;
  gap: $space-2;
  margin-left: auto;
}

.btn-search, .btn-reset {
  display: flex;
  align-items: center;
  gap: $space-2;
  padding: $space-2 $space-4;
  border-radius: $radius-lg;
  font-size: $text-sm;
  font-weight: $font-medium;
  cursor: pointer;
  transition: all $transition-fast;

  svg {
    width: 16px;
    height: 16px;
  }
}

.btn-search {
  background: $gradient-primary;
  border: none;
  color: #fff;

  &:hover {
    box-shadow: $shadow-glow;
  }
}

.btn-reset {
  background: #fff;
  border: 1px solid $color-neutral-200;
  color: $color-neutral-600;

  &:hover {
    border-color: $color-primary-300;
    color: $color-primary-500;
  }
}

// ==================== Table ====================

.table-card {
  background: #fff;
  border-radius: $radius-xl;
  box-shadow: $shadow-md;
  overflow: hidden;
}

.custom-table {
  :deep(.el-table__header-wrapper) {
    th {
      background: $color-neutral-50;
      font-weight: $font-semibold;
      color: $color-neutral-700;
      font-size: $text-sm;
    }
  }

  :deep(.el-table__body-wrapper) {
    td {
      padding: $space-4 0;
    }

    .el-table__row:hover > td {
      background: $color-primary-50 !important;
    }
  }
}

.device-name-cell {
  display: flex;
  align-items: center;
  gap: $space-2;
}

.device-type-icon {
  width: 32px;
  height: 32px;
  border-radius: $radius-md;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;

  svg {
    width: 16px;
    height: 16px;
  }

  &.type-temperature { background: rgba(#e0a718, 0.15); color: #e0a718; }
  &.type-humidity { background: rgba(#3069b9, 0.15); color: #3069b9; }
  &.type-soil_moisture { background: rgba($color-primary-500, 0.15); color: $color-primary-500; }
  &.type-irrigation { background: rgba(#2196f3, 0.15); color: #2196f3; }
}

.type-badge {
  display: inline-block;
  padding: $space-1 $space-2;
  background: $color-neutral-100;
  border-radius: $radius-sm;
  font-size: $text-xs;
  color: $color-neutral-600;
}

.status-cell {
  display: inline-flex;
  align-items: center;
  gap: $space-2;
  padding: $space-1 $space-3;
  border-radius: $radius-full;
  font-size: $text-xs;
  font-weight: $font-medium;

  .status-indicator {
    width: 6px;
    height: 6px;
    border-radius: $radius-full;
  }

  &.status-online {
    background: $color-success-light;
    color: $color-success;
    .status-indicator { background: $color-success; }
  }

  &.status-offline {
    background: $color-neutral-100;
    color: $color-neutral-600;
    .status-indicator { background: $color-neutral-400; }
  }

  &.status-fault {
    background: $color-danger-light;
    color: $color-danger;
    .status-indicator { background: $color-danger; }
  }

  &.status-maintenance {
    background: $color-warning-light;
    color: darken($color-warning, 20%);
    .status-indicator { background: $color-warning; }
  }
}

.mode-badge {
  display: inline-block;
  padding: $space-1 $space-2;
  border-radius: $radius-sm;
  font-size: $text-xs;
  font-weight: $font-medium;

  &.mode-auto {
    background: rgba($color-primary-500, 0.1);
    color: $color-primary-600;
  }

  &.mode-manual {
    background: $color-neutral-100;
    color: $color-neutral-600;
  }
}

.value-cell {
  font-family: $font-mono;
  font-weight: $font-medium;
  color: $color-primary-600;

  small {
    color: $color-neutral-400;
    font-size: $text-xs;
  }
}

.empty-value {
  color: $color-neutral-300;
}

.farm-cell {
  display: flex;
  align-items: center;
  gap: $space-2;
  font-size: $text-sm;
  color: $color-neutral-600;

  svg {
    width: 14px;
    height: 14px;
    color: $color-neutral-400;
  }
}

.time-cell {
  font-family: $font-mono;
  font-size: $text-xs;
  color: $color-neutral-500;
}

.action-buttons {
  display: flex;
  gap: $space-2;
}

.action-btn-small {
  display: inline-flex;
  align-items: center;
  gap: $space-1;
  padding: $space-1 $space-2;
  border: none;
  border-radius: $radius-md;
  font-size: $text-xs;
  font-weight: $font-medium;
  cursor: pointer;
  transition: all $transition-fast;

  svg {
    width: 14px;
    height: 14px;
  }

  &.edit {
    background: rgba($color-primary-500, 0.1);
    color: $color-primary-600;

    &:hover {
      background: rgba($color-primary-500, 0.2);
    }
  }

  &.delete {
    background: rgba($color-danger, 0.1);
    color: $color-danger;

    &:hover {
      background: rgba($color-danger, 0.2);
    }
  }
}

.pagination-wrapper {
  display: flex;
  justify-content: flex-end;
  padding: $space-4 $space-5;
  border-top: 1px solid $color-neutral-100;
}

// ==================== Dialog ====================

.device-form {
  :deep(.el-form-item__label) {
    font-weight: $font-medium;
    color: $color-neutral-700;
  }

  :deep(.el-input__wrapper),
  :deep(.el-textarea__inner) {
    border-radius: $radius-lg;
  }
}

.range-inputs {
  display: flex;
  align-items: center;
  gap: $space-2;

  .el-input {
    flex: 1;
  }

  .separator {
    color: $color-neutral-400;
  }
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: $space-3;
}

.btn-cancel, .btn-submit {
  padding: $space-2 $space-5;
  border-radius: $radius-lg;
  font-size: $text-sm;
  font-weight: $font-medium;
  cursor: pointer;
  transition: all $transition-fast;
}

.btn-cancel {
  background: #fff;
  border: 1px solid $color-neutral-200;
  color: $color-neutral-600;

  &:hover {
    border-color: $color-neutral-300;
  }
}

.btn-submit {
  background: $gradient-primary;
  border: none;
  color: #fff;

  &:hover:not(:disabled) {
    box-shadow: $shadow-glow;
  }

  &:disabled {
    opacity: 0.6;
    cursor: not-allowed;
  }
}
</style>
