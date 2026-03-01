<template>
  <div class="farm-management">
    <!-- Header -->
    <el-card shadow="never" class="header-card">
      <el-row :gutter="20" align="middle">
        <el-col :span="16">
          <el-form :inline="true">
            <el-form-item>
              <el-input v-model="searchKeyword" placeholder="搜索农场名称或编号" clearable :prefix-icon="Search" />
            </el-form-item>
            <el-form-item>
              <el-select v-model="filterStatus" placeholder="状态" clearable style="width: 100px">
                <el-option label="启用" :value="1" />
                <el-option label="禁用" :value="0" />
              </el-select>
            </el-form-item>
          </el-form>
        </el-col>
        <el-col :span="8" style="text-align: right">
          <el-button type="primary" :icon="Plus" @click="handleAdd">新增农场</el-button>
        </el-col>
      </el-row>
    </el-card>

    <!-- Farm cards -->
    <el-row :gutter="20" class="farm-cards">
      <el-col :xs="24" :sm="12" :md="8" :lg="6" v-for="farm in filteredFarms" :key="farm.id">
        <el-card shadow="hover" class="farm-card">
          <div class="farm-header">
            <div class="farm-icon">
              <el-icon :size="32"><OfficeBuilding /></el-icon>
            </div>
            <div class="farm-info">
              <h3>{{ farm.name }}</h3>
              <span class="farm-code">{{ farm.code }}</span>
            </div>
            <el-tag :type="farm.is_active ? 'success' : 'info'" size="small">
              {{ farm.is_active ? '启用' : '禁用' }}
            </el-tag>
          </div>

          <el-divider />

          <div class="farm-body">
            <div class="info-item">
              <span class="label">类型:</span>
              <span class="value">{{ farmTypeLabels[farm.farm_type] }}</span>
            </div>
            <div class="info-item">
              <span class="label">地址:</span>
              <span class="value">{{ farm.address || '-' }}</span>
            </div>
            <div class="info-item">
              <span class="label">面积:</span>
              <span class="value">{{ farm.area ? `${farm.area} m²` : '-' }}</span>
            </div>
            <div class="info-item" v-if="farm.description">
              <span class="label">描述:</span>
              <span class="value desc">{{ farm.description }}</span>
            </div>
          </div>

          <div class="farm-footer">
            <el-button type="primary" link size="small" @click="handleEdit(farm)">编辑</el-button>
            <el-button type="primary" link size="small" @click="handleViewDevices(farm)">设备</el-button>
            <el-button type="primary" link size="small" @click="handleViewCrops(farm)">作物</el-button>
            <el-button type="danger" link size="small" @click="handleDelete(farm)">删除</el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-empty v-if="!filteredFarms.length && !loading" description="暂无农场数据">
      <el-button type="primary" @click="handleAdd">新增农场</el-button>
    </el-empty>

    <!-- Add/Edit Dialog -->
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="600px" destroy-on-close>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="农场名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入农场名称" />
        </el-form-item>
        <el-form-item label="农场编号" prop="code">
          <el-input v-model="form.code" placeholder="请输入农场编号" />
        </el-form-item>
        <el-form-item label="农场类型" prop="farm_type">
          <el-select v-model="form.farm_type" placeholder="请选择类型" style="width: 100%">
            <el-option label="温室" value="greenhouse" />
            <el-option label="露天" value="open_field" />
            <el-option label="果园" value="orchard" />
            <el-option label="畜牧" value="livestock" />
          </el-select>
        </el-form-item>
        <el-form-item label="地址">
          <el-input v-model="form.address" placeholder="请输入地址" />
        </el-form-item>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="经度">
              <el-input-number v-model="form.latitude" :precision="6" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="纬度">
              <el-input-number v-model="form.longitude" :precision="6" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="面积(m²)">
          <el-input-number v-model="form.area" :min="0" style="width: 100%" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="3" placeholder="请输入描述" />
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
import { useRouter } from 'vue-router'
import { Search, Plus, OfficeBuilding } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { farmApi, type Farm } from '@/api'

const router = useRouter()

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const dialogTitle = ref('新增农场')
const formRef = ref<FormInstance>()
const farms = ref<Farm[]>([])
const editingId = ref<number | null>(null)
const searchKeyword = ref('')
const filterStatus = ref<number | undefined>()

const farmTypeLabels: Record<string, string> = {
  greenhouse: '温室',
  open_field: '露天',
  orchard: '果园',
  livestock: '畜牧',
}

const form = reactive({
  name: '',
  code: '',
  farm_type: 'open_field',
  address: '',
  latitude: undefined as number | undefined,
  longitude: undefined as number | undefined,
  area: undefined as number | undefined,
  description: '',
  is_active: 1,
})

const rules: FormRules = {
  name: [{ required: true, message: '请输入农场名称', trigger: 'blur' }],
  code: [{ required: true, message: '请输入农场编号', trigger: 'blur' }],
  farm_type: [{ required: true, message: '请选择农场类型', trigger: 'change' }],
}

const filteredFarms = computed(() => {
  let result = farms.value

  if (searchKeyword.value) {
    const keyword = searchKeyword.value.toLowerCase()
    result = result.filter(f =>
      f.name.toLowerCase().includes(keyword) ||
      f.code.toLowerCase().includes(keyword)
    )
  }

  if (filterStatus.value !== undefined) {
    result = result.filter(f => f.is_active === filterStatus.value)
  }

  return result
})

async function fetchData() {
  loading.value = true
  try {
    const response = await farmApi.getFarms({ limit: 100 })
    farms.value = response.items
  } catch (error) {
    console.error('Failed to fetch farms:', error)
  } finally {
    loading.value = false
  }
}

function resetForm() {
  form.name = ''
  form.code = ''
  form.farm_type = 'open_field'
  form.address = ''
  form.latitude = undefined
  form.longitude = undefined
  form.area = undefined
  form.description = ''
  form.is_active = 1
  editingId.value = null
}

function handleAdd() {
  resetForm()
  dialogTitle.value = '新增农场'
  dialogVisible.value = true
}

function handleEdit(row: Farm) {
  resetForm()
  dialogTitle.value = '编辑农场'
  editingId.value = row.id

  Object.assign(form, {
    name: row.name,
    code: row.code,
    farm_type: row.farm_type,
    address: row.address || '',
    latitude: row.latitude ?? undefined,
    longitude: row.longitude ?? undefined,
    area: row.area ?? undefined,
    description: row.description || '',
    is_active: row.is_active,
  })

  dialogVisible.value = true
}

async function handleDelete(row: Farm) {
  try {
    await ElMessageBox.confirm(`确定要删除农场 "${row.name}" 吗？`, '提示', { type: 'warning' })
    await farmApi.deleteFarm(row.id)
    ElMessage.success('删除成功')
    fetchData()
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || '删除失败')
    }
  }
}

function handleViewDevices(farm: Farm) {
  router.push({ path: '/device/list', query: { farm_id: farm.id } })
}

function handleViewCrops(farm: Farm) {
  router.push({ path: '/crop', query: { farm_id: farm.id } })
}

async function handleSubmit() {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (!valid) return

    submitLoading.value = true
    try {
      if (editingId.value) {
        await farmApi.updateFarm(editingId.value, form)
        ElMessage.success('更新成功')
      } else {
        await farmApi.createFarm(form)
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
  fetchData()
})
</script>

<style scoped lang="scss">
.farm-management {
  .header-card {
    margin-bottom: 20px;
  }

  .farm-cards {
    .farm-card {
      margin-bottom: 20px;

      .farm-header {
        display: flex;
        align-items: center;
        gap: 12px;

        .farm-icon {
          width: 48px;
          height: 48px;
          border-radius: 8px;
          background: #f0f2f5;
          display: flex;
          align-items: center;
          justify-content: center;
          color: #409eff;
        }

        .farm-info {
          flex: 1;

          h3 {
            margin: 0 0 4px;
            font-size: 16px;
          }

          .farm-code {
            font-size: 12px;
            color: #909399;
          }
        }
      }

      .farm-body {
        .info-item {
          display: flex;
          margin-bottom: 8px;
          font-size: 13px;

          .label {
            color: #909399;
            width: 50px;
            flex-shrink: 0;
          }

          .value {
            color: #303133;
            flex: 1;

            &.desc {
              overflow: hidden;
              text-overflow: ellipsis;
              display: -webkit-box;
              -webkit-line-clamp: 2;
              -webkit-box-orient: vertical;
            }
          }
        }
      }

      .farm-footer {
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
