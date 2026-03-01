<template>
  <div class="crop-management">
    <!-- Filters -->
    <el-card shadow="never" class="filter-card">
      <el-form :inline="true" :model="filters">
        <el-form-item label="农场">
          <el-select v-model="filters.farm_id" placeholder="选择农场" clearable>
            <el-option v-for="farm in farms" :key="farm.id" :label="farm.name" :value="farm.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="filters.status" placeholder="选择状态" clearable>
            <el-option label="计划中" value="planned" />
            <el-option label="已种植" value="planted" />
            <el-option label="生长中" value="growing" />
            <el-option label="开花期" value="flowering" />
            <el-option label="结果期" value="fruiting" />
            <el-option label="收获期" value="harvesting" />
            <el-option label="已完成" value="completed" />
            <el-option label="失败" value="failed" />
          </el-select>
        </el-form-item>
        <el-form-item label="类别">
          <el-select v-model="filters.category" placeholder="选择类别" clearable>
            <el-option label="蔬菜" value="vegetable" />
            <el-option label="水果" value="fruit" />
            <el-option label="谷物" value="grain" />
            <el-option label="豆类" value="legume" />
            <el-option label="根茎类" value="root" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :icon="Search" @click="fetchData">查询</el-button>
          <el-button :icon="Plus" @click="handleAdd">新增作物</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- Stats -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card shadow="hover">
          <el-statistic title="作物总数" :value="stats.total" />
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <el-statistic title="生长中" :value="stats.by_status?.growing || 0" />
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <el-statistic title="收获期" :value="stats.by_status?.harvesting || 0" />
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <el-statistic title="已完成" :value="stats.by_status?.completed || 0" />
        </el-card>
      </el-col>
    </el-row>

    <!-- Table -->
    <el-card shadow="hover">
      <el-table :data="tableData" v-loading="loading" stripe>
        <el-table-column prop="name" label="作物名称" min-width="120" />
        <el-table-column prop="variety" label="品种" width="100">
          <template #default="{ row }">{{ row.variety || '-' }}</template>
        </el-table-column>
        <el-table-column prop="category" label="类别" width="100">
          <template #default="{ row }">{{ cropCategoryLabels[row.category] }}</template>
        </el-table-column>
        <el-table-column prop="farm_id" label="所属农场" width="120">
          <template #default="{ row }">{{ getFarmName(row.farm_id) }}</template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small">
              {{ cropStatusLabels[row.status] }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="growth_days" label="生长天数" width="100" />
        <el-table-column prop="planting_date" label="种植日期" width="120">
          <template #default="{ row }">{{ row.planting_date || '-' }}</template>
        </el-table-column>
        <el-table-column prop="expected_harvest_date" label="预计收获" width="120">
          <template #default="{ row }">{{ row.expected_harvest_date || '-' }}</template>
        </el-table-column>
        <el-table-column prop="expected_yield" label="预期产量" width="100">
          <template #default="{ row }">{{ row.expected_yield ? `${row.expected_yield} kg` : '-' }}</template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleEdit(row)">编辑</el-button>
            <el-button type="success" link size="small" @click="handleUpdateStatus(row)">更新状态</el-button>
            <el-button type="danger" link size="small" @click="handleDelete(row)">删除</el-button>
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

    <!-- Add/Edit Dialog -->
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="600px" destroy-on-close>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="作物名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入作物名称" />
        </el-form-item>
        <el-form-item label="品种">
          <el-input v-model="form.variety" placeholder="请输入品种" />
        </el-form-item>
        <el-form-item label="类别" prop="category">
          <el-select v-model="form.category" placeholder="请选择类别" style="width: 100%">
            <el-option label="蔬菜" value="vegetable" />
            <el-option label="水果" value="fruit" />
            <el-option label="谷物" value="grain" />
            <el-option label="豆类" value="legume" />
            <el-option label="根茎类" value="root" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item label="所属农场" prop="farm_id">
          <el-select v-model="form.farm_id" placeholder="请选择农场" style="width: 100%">
            <el-option v-for="farm in farms" :key="farm.id" :label="farm.name" :value="farm.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="地块编号">
          <el-input v-model="form.plot_number" placeholder="请输入地块编号" />
        </el-form-item>
        <el-form-item label="种植面积(m²)">
          <el-input-number v-model="form.planting_area" :min="0" style="width: 100%" />
        </el-form-item>
        <el-form-item label="种植日期">
          <el-date-picker v-model="form.planting_date" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
        <el-form-item label="预计收获日期">
          <el-date-picker v-model="form.expected_harvest_date" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
        <el-form-item label="预期产量(kg)">
          <el-input-number v-model="form.expected_yield" :min="0" style="width: 100%" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.notes" type="textarea" :rows="3" placeholder="请输入备注" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>

    <!-- Status Update Dialog -->
    <el-dialog v-model="statusDialogVisible" title="更新作物状态" width="400px">
      <el-form label-width="100px">
        <el-form-item label="当前状态">
          <el-select v-model="statusForm.status" placeholder="请选择状态" style="width: 100%">
            <el-option label="计划中" value="planned" />
            <el-option label="已种植" value="planted" />
            <el-option label="生长中" value="growing" />
            <el-option label="开花期" value="flowering" />
            <el-option label="结果期" value="fruiting" />
            <el-option label="收获期" value="harvesting" />
            <el-option label="已完成" value="completed" />
            <el-option label="失败" value="failed" />
          </el-select>
        </el-form-item>
        <el-form-item label="生长阶段">
          <el-input v-model="statusForm.growth_stage" placeholder="如: 苗期、开花期" />
        </el-form-item>
        <el-form-item label="实际产量(kg)">
          <el-input-number v-model="statusForm.actual_yield" :min="0" style="width: 100%" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="statusDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmitStatus">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { Search, Plus } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { cropApi, cropStatusLabels, cropCategoryLabels, type Crop } from '@/api'
import { useFarmStore } from '@/stores'

const farmStore = useFarmStore()

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const statusDialogVisible = ref(false)
const dialogTitle = ref('新增作物')
const formRef = ref<FormInstance>()
const tableData = ref<Crop[]>([])
const farms = ref<any[]>([])
const editingId = ref<number | null>(null)
const editingCrop = ref<Crop | null>(null)

const filters = reactive({
  farm_id: undefined as number | undefined,
  status: undefined as string | undefined,
  category: undefined as string | undefined,
})

const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0,
})

const stats = ref({
  total: 0,
  by_status: {} as Record<string, number>,
  by_category: {} as Record<string, number>,
})

const form = reactive({
  name: '',
  variety: '',
  category: 'vegetable',
  farm_id: undefined as number | undefined,
  plot_number: '',
  planting_area: undefined as number | undefined,
  planting_date: '',
  expected_harvest_date: '',
  expected_yield: undefined as number | undefined,
  notes: '',
})

const statusForm = reactive({
  status: '',
  growth_stage: '',
  actual_yield: undefined as number | undefined,
})

const rules: FormRules = {
  name: [{ required: true, message: '请输入作物名称', trigger: 'blur' }],
  category: [{ required: true, message: '请选择类别', trigger: 'change' }],
  farm_id: [{ required: true, message: '请选择农场', trigger: 'change' }],
}

const cropStatusLabels: Record<string, string> = {
  planned: '计划中',
  planted: '已种植',
  growing: '生长中',
  flowering: '开花期',
  fruiting: '结果期',
  harvesting: '收获期',
  completed: '已完成',
  failed: '失败',
}

const cropCategoryLabels: Record<string, string> = {
  vegetable: '蔬菜',
  fruit: '水果',
  grain: '谷物',
  legume: '豆类',
  root: '根茎类',
  other: '其他',
}

function getStatusType(status: string) {
  const types: Record<string, any> = {
    planned: 'info',
    planted: 'info',
    growing: 'primary',
    flowering: 'warning',
    fruiting: 'warning',
    harvesting: 'success',
    completed: 'success',
    failed: 'danger',
  }
  return types[status] || 'info'
}

function getFarmName(farmId: number) {
  const farm = farms.value.find(f => f.id === farmId)
  return farm?.name || '-'
}

async function fetchData() {
  loading.value = true
  try {
    const params: any = {
      skip: (pagination.page - 1) * pagination.pageSize,
      limit: pagination.pageSize,
    }
    if (filters.farm_id) params.farm_id = filters.farm_id
    if (filters.status) params.status = filters.status
    if (filters.category) params.category = filters.category

    const response = await cropApi.getCrops(params)
    tableData.value = response.items
    pagination.total = response.total

    stats.value = await cropApi.getCropStats()
  } catch (error) {
    console.error('Failed to fetch crops:', error)
  } finally {
    loading.value = false
  }
}

function resetForm() {
  Object.assign(form, {
    name: '',
    variety: '',
    category: 'vegetable',
    farm_id: undefined,
    plot_number: '',
    planting_area: undefined,
    planting_date: '',
    expected_harvest_date: '',
    expected_yield: undefined,
    notes: '',
  })
  editingId.value = null
}

function handleAdd() {
  resetForm()
  dialogTitle.value = '新增作物'
  dialogVisible.value = true
}

function handleEdit(row: Crop) {
  resetForm()
  dialogTitle.value = '编辑作物'
  editingId.value = row.id

  Object.assign(form, {
    name: row.name,
    variety: row.variety || '',
    category: row.category,
    farm_id: row.farm_id,
    plot_number: row.plot_number || '',
    planting_area: row.planting_area ?? undefined,
    planting_date: row.planting_date || '',
    expected_harvest_date: row.expected_harvest_date || '',
    expected_yield: row.expected_yield ?? undefined,
    notes: row.notes || '',
  })

  dialogVisible.value = true
}

function handleUpdateStatus(row: Crop) {
  editingCrop.value = row
  statusForm.status = row.status
  statusForm.growth_stage = row.growth_stage || ''
  statusForm.actual_yield = row.actual_yield ?? undefined
  statusDialogVisible.value = true
}

async function handleSubmitStatus() {
  if (!editingCrop.value) return

  submitLoading.value = true
  try {
    await cropApi.updateCrop(editingCrop.value.id, statusForm)
    ElMessage.success('状态更新成功')
    statusDialogVisible.value = false
    fetchData()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '更新失败')
  } finally {
    submitLoading.value = false
  }
}

async function handleDelete(row: Crop) {
  try {
    await ElMessageBox.confirm(`确定要删除作物 "${row.name}" 吗？`, '提示', { type: 'warning' })
    await cropApi.deleteCrop(row.id)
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
        await cropApi.updateCrop(editingId.value, form)
        ElMessage.success('更新成功')
      } else {
        await cropApi.createCrop(form)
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
.crop-management {
  .filter-card {
    margin-bottom: 20px;
  }

  .stats-row {
    margin-bottom: 20px;
  }
}
</style>
