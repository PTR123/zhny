<template>
  <div class="alert-threshold">
    <!-- Header -->
    <el-card shadow="never" class="header-card">
      <el-form :inline="true">
        <el-form-item label="农场">
          <el-select v-model="selectedFarmId" placeholder="选择农场" clearable @change="fetchData">
            <el-option v-for="farm in farms" :key="farm.id" :label="farm.name" :value="farm.id" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :icon="Plus" @click="handleAdd">新增阈值</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- Threshold cards -->
    <el-row :gutter="20" class="threshold-cards">
      <el-col :xs="24" :sm="12" :md="8" :lg="6" v-for="threshold in thresholds" :key="threshold.id">
        <el-card shadow="hover" class="threshold-card">
          <div class="threshold-header">
            <span class="threshold-name">{{ threshold.name }}</span>
            <el-tag :type="threshold.is_active ? 'success' : 'info'" size="small">
              {{ threshold.is_active ? '启用' : '禁用' }}
            </el-tag>
          </div>

          <el-divider />

          <div class="threshold-body">
            <div class="info-item">
              <span class="label">预警类型:</span>
              <span class="value">{{ alertTypeLabels[threshold.alert_type] }}</span>
            </div>
            <div class="info-item">
              <span class="label">阈值范围:</span>
              <span class="value">
                {{ threshold.min_value ?? '-∞' }} ~ {{ threshold.max_value ?? '+∞' }}
                {{ threshold.unit || '' }}
              </span>
            </div>
            <div class="info-item">
              <span class="label">通知方式:</span>
              <span class="value">
                <el-tag v-if="threshold.notify_email" size="small" style="margin-right: 4px">邮件</el-tag>
                <el-tag v-if="threshold.notify_sms" size="small" style="margin-right: 4px">短信</el-tag>
                <el-tag v-if="threshold.notify_wechat" size="small">微信</el-tag>
              </span>
            </div>
          </div>

          <div class="threshold-footer">
            <el-button type="primary" link size="small" @click="handleEdit(threshold)">编辑</el-button>
            <el-button type="danger" link size="small" @click="handleDelete(threshold)">删除</el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-empty v-if="!thresholds.length && !loading" description="暂无预警阈值配置">
      <el-button type="primary" @click="handleAdd">新增阈值</el-button>
    </el-empty>

    <!-- Add/Edit Dialog -->
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="500px" destroy-on-close>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="阈值名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入阈值名称" />
        </el-form-item>
        <el-form-item label="所属农场" prop="farm_id">
          <el-select v-model="form.farm_id" placeholder="请选择农场" style="width: 100%">
            <el-option v-for="farm in farms" :key="farm.id" :label="farm.name" :value="farm.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="预警类型" prop="alert_type">
          <el-select v-model="form.alert_type" placeholder="请选择类型" style="width: 100%">
            <el-option label="温度过高" value="temperature_high" />
            <el-option label="温度过低" value="temperature_low" />
            <el-option label="湿度过高" value="humidity_high" />
            <el-option label="湿度过低" value="humidity_low" />
            <el-option label="土壤湿度过低" value="soil_moisture_low" />
            <el-option label="土壤PH异常" value="soil_ph_abnormal" />
            <el-option label="设备离线" value="device_offline" />
            <el-option label="设备故障" value="device_fault" />
            <el-option label="电量低" value="power_low" />
            <el-option label="自定义" value="custom" />
          </el-select>
        </el-form-item>
        <el-form-item label="最小阈值">
          <el-input-number v-model="form.min_value" style="width: 100%" />
        </el-form-item>
        <el-form-item label="最大阈值">
          <el-input-number v-model="form.max_value" style="width: 100%" />
        </el-form-item>
        <el-form-item label="单位">
          <el-input v-model="form.unit" placeholder="如: °C, %, ppm" />
        </el-form-item>
        <el-form-item label="通知方式">
          <el-checkbox v-model="notifyEmail">邮件</el-checkbox>
          <el-checkbox v-model="notifySms">短信</el-checkbox>
          <el-checkbox v-model="notifyWechat">微信</el-checkbox>
        </el-form-item>
        <el-form-item label="状态">
          <el-switch v-model="form.is_active" :active-value="1" :inactive-value="0" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { alertApi, alertTypeLabels, type AlertThreshold } from '@/api'
import { useFarmStore } from '@/stores'

const farmStore = useFarmStore()

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const dialogTitle = ref('新增阈值')
const formRef = ref<FormInstance>()
const thresholds = ref<AlertThreshold[]>([])
const farms = ref<any[]>([])
const selectedFarmId = ref<number | undefined>()
const editingId = ref<number | null>(null)

const notifyEmail = ref(true)
const notifySms = ref(false)
const notifyWechat = ref(false)

const form = reactive({
  name: '',
  farm_id: undefined as number | undefined,
  alert_type: '',
  min_value: undefined as number | undefined,
  max_value: undefined as number | undefined,
  unit: '',
  notify_email: 1,
  notify_sms: 0,
  notify_wechat: 0,
  is_active: 1,
})

const rules: FormRules = {
  name: [{ required: true, message: '请输入阈值名称', trigger: 'blur' }],
  farm_id: [{ required: true, message: '请选择农场', trigger: 'change' }],
  alert_type: [{ required: true, message: '请选择预警类型', trigger: 'change' }],
}

async function fetchData() {
  loading.value = true
  try {
    const params: any = { limit: 100 }
    if (selectedFarmId.value) params.farm_id = selectedFarmId.value

    const response = await alertApi.getThresholds(params)
    thresholds.value = response.items
  } catch (error) {
    console.error('Failed to fetch thresholds:', error)
  } finally {
    loading.value = false
  }
}

function resetForm() {
  Object.assign(form, {
    name: '',
    farm_id: undefined,
    alert_type: '',
    min_value: undefined,
    max_value: undefined,
    unit: '',
    notify_email: 1,
    notify_sms: 0,
    notify_wechat: 0,
    is_active: 1,
  })
  notifyEmail.value = true
  notifySms.value = false
  notifyWechat.value = false
  editingId.value = null
}

function handleAdd() {
  resetForm()
  dialogTitle.value = '新增阈值'
  dialogVisible.value = true
}

function handleEdit(row: AlertThreshold) {
  resetForm()
  dialogTitle.value = '编辑阈值'
  editingId.value = row.id

  Object.assign(form, {
    name: row.name,
    farm_id: row.farm_id,
    alert_type: row.alert_type,
    min_value: row.min_value ?? undefined,
    max_value: row.max_value ?? undefined,
    unit: row.unit || '',
    notify_email: row.notify_email,
    notify_sms: row.notify_sms,
    notify_wechat: row.notify_wechat,
    is_active: row.is_active,
  })

  notifyEmail.value = !!row.notify_email
  notifySms.value = !!row.notify_sms
  notifyWechat.value = !!row.notify_wechat

  dialogVisible.value = true
}

async function handleDelete(row: AlertThreshold) {
  try {
    await ElMessageBox.confirm(`确定要删除阈值 "${row.name}" 吗？`, '提示', { type: 'warning' })
    await alertApi.deleteThreshold(row.id)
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

    form.notify_email = notifyEmail.value ? 1 : 0
    form.notify_sms = notifySms.value ? 1 : 0
    form.notify_wechat = notifyWechat.value ? 1 : 0

    submitLoading.value = true
    try {
      if (editingId.value) {
        await alertApi.updateThreshold(editingId.value, form)
        ElMessage.success('更新成功')
      } else {
        await alertApi.createThreshold(form)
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
.alert-threshold {
  .header-card {
    margin-bottom: 20px;
  }

  .threshold-cards {
    .threshold-card {
      margin-bottom: 20px;

      .threshold-header {
        display: flex;
        justify-content: space-between;
        align-items: center;

        .threshold-name {
          font-weight: bold;
          font-size: 16px;
        }
      }

      .threshold-body {
        .info-item {
          display: flex;
          margin-bottom: 12px;
          font-size: 13px;

          .label {
            color: #909399;
            width: 70px;
            flex-shrink: 0;
          }

          .value {
            color: #303133;
            flex: 1;
          }
        }
      }

      .threshold-footer {
        display: flex;
        justify-content: flex-end;
        gap: 8px;
        padding-top: 12px;
        border-top: 1px solid #ebeef5;
      }
    }
  }
}
</style>
