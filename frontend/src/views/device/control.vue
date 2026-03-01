<template>
  <div class="device-control">
    <!-- Farm selector -->
    <el-card shadow="never" class="filter-card">
      <el-form :inline="true">
        <el-form-item label="农场">
          <el-select v-model="selectedFarmId" placeholder="选择农场" clearable @change="fetchDevices">
            <el-option v-for="farm in farms" :key="farm.id" :label="farm.name" :value="farm.id" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :icon="Refresh" @click="fetchDevices">刷新</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- Controller devices -->
    <el-row :gutter="20">
      <el-col :xs="24" :sm="12" :md="8" :lg="6" v-for="device in controllers" :key="device.id">
        <el-card shadow="hover" class="control-card">
          <div class="control-header">
            <span class="device-name">{{ device.name }}</span>
            <el-tag :type="getStatusType(device.status)" size="small">
              {{ deviceStatusLabels[device.status] }}
            </el-tag>
          </div>

          <div class="control-type">
            <el-icon :size="24">
              <component :is="getDeviceIcon(device.device_type)" />
            </el-icon>
            <span>{{ deviceTypeLabels[device.device_type] }}</span>
          </div>

          <div class="control-status">
            <div class="status-item">
              <span class="label">当前模式:</span>
              <el-tag size="small" :type="device.mode === 'auto' ? 'success' : 'info'">
                {{ deviceModeLabels[device.mode] }}
              </el-tag>
            </div>
            <div class="status-item" v-if="device.current_value !== null">
              <span class="label">当前值:</span>
              <span class="value">{{ device.current_value }} {{ device.unit || '' }}</span>
            </div>
          </div>

          <el-divider />

          <div class="control-actions">
            <div class="mode-switch">
              <span>模式切换:</span>
              <el-radio-group v-model="device.mode" size="small" @change="handleModeChange(device)">
                <el-radio-button label="manual">手动</el-radio-button>
                <el-radio-button label="auto">自动</el-radio-button>
              </el-radio-group>
            </div>

            <div class="value-control" v-if="device.mode === 'manual'">
              <span>控制值:</span>
              <el-slider
                v-model="device.current_value"
                :min="device.min_value || 0"
                :max="device.max_value || 100"
                :step="1"
                show-input
                @change="handleValueChange(device)"
              />
            </div>

            <div class="quick-actions">
              <el-button
                :type="device.current_value && device.current_value > 0 ? 'danger' : 'success'"
                size="small"
                @click="handleToggle(device)"
              >
                {{ device.current_value && device.current_value > 0 ? '关闭' : '开启' }}
              </el-button>
            </div>
          </div>

          <div class="control-footer">
            <span>农场: {{ getFarmName(device.farm_id) }}</span>
            <span>{{ device.last_seen ? formatDate(device.last_seen, 'MM-DD HH:mm') : '-' }}</span>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-empty v-if="!controllers.length && !loading" description="暂无可控制的设备">
      <el-button type="primary" @click="fetchDevices">刷新</el-button>
    </el-empty>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { Refresh } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import {
  deviceApi,
  deviceTypeLabels,
  deviceStatusLabels,
  deviceModeLabels,
  type Device,
  DeviceType,
} from '@/api'
import { useFarmStore } from '@/stores'
import { formatDate } from '@/utils'

const farmStore = useFarmStore()

const loading = ref(false)
const selectedFarmId = ref<number | undefined>()
const devices = ref<Device[]>([])
const farms = ref<any[]>([])

// Controller device types
const controllerTypes = [
  'irrigation', 'ventilation', 'lighting', 'heating', 'cooling', 'fertilization'
]

const controllers = computed(() =>
  devices.value.filter(d =>
    controllerTypes.includes(d.device_type) && d.is_active
  )
)

function getStatusType(status: string) {
  const types: Record<string, any> = {
    online: 'success',
    offline: 'info',
    fault: 'danger',
    maintenance: 'warning',
  }
  return types[status] || 'info'
}

function getDeviceIcon(type: string) {
  const icons: Record<string, string> = {
    irrigation: 'CoffeeCup',
    ventilation: 'WindPower',
    lighting: 'Sunny',
    heating: 'Sunrise',
    cooling: 'IceCream',
    fertilization: 'Grass',
  }
  return icons[type] || 'Cpu'
}

function getFarmName(farmId: number) {
  const farm = farms.value.find(f => f.id === farmId)
  return farm?.name || '-'
}

async function fetchDevices() {
  loading.value = true
  try {
    const params: any = { limit: 100 }
    if (selectedFarmId.value) params.farm_id = selectedFarmId.value

    const response = await deviceApi.getDevices(params)
    devices.value = response.items
  } catch (error) {
    console.error('Failed to fetch devices:', error)
  } finally {
    loading.value = false
  }
}

async function handleModeChange(device: Device) {
  try {
    await deviceApi.controlDevice(device.id, { mode: device.mode })
    ElMessage.success('模式切换成功')
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '切换失败')
    // Revert
    fetchDevices()
  }
}

async function handleValueChange(device: Device) {
  try {
    await deviceApi.controlDevice(device.id, { value: device.current_value })
    ElMessage.success('设置成功')
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '设置失败')
  }
}

async function handleToggle(device: Device) {
  const newValue = device.current_value && device.current_value > 0 ? 0 : (device.max_value || 100)
  try {
    await deviceApi.controlDevice(device.id, { value: newValue })
    device.current_value = newValue
    ElMessage.success(newValue > 0 ? '已开启' : '已关闭')
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '操作失败')
  }
}

onMounted(() => {
  farms.value = farmStore.farms
  fetchDevices()
})
</script>

<style scoped lang="scss">
.device-control {
  .filter-card {
    margin-bottom: 20px;
  }

  .control-card {
    margin-bottom: 20px;

    .control-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 12px;

      .device-name {
        font-weight: bold;
        font-size: 16px;
      }
    }

    .control-type {
      display: flex;
      align-items: center;
      gap: 8px;
      margin-bottom: 16px;
      color: #606266;
    }

    .control-status {
      .status-item {
        display: flex;
        justify-content: space-between;
        margin-bottom: 8px;

        .label {
          color: #909399;
        }

        .value {
          font-weight: 500;
          color: #409eff;
        }
      }
    }

    .control-actions {
      .mode-switch {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 16px;
      }

      .value-control {
        margin-bottom: 16px;

        > span {
          display: block;
          margin-bottom: 8px;
          color: #909399;
        }
      }

      .quick-actions {
        display: flex;
        justify-content: center;
      }
    }

    .control-footer {
      display: flex;
      justify-content: space-between;
      margin-top: 12px;
      padding-top: 12px;
      border-top: 1px solid #ebeef5;
      font-size: 12px;
      color: #909399;
    }
  }
}
</style>
