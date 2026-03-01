<template>
  <div class="history-data">
    <!-- Filters -->
    <el-card shadow="never" class="filter-card">
      <el-form :inline="true" :model="filters">
        <el-form-item label="农场">
          <el-select v-model="filters.farm_id" placeholder="选择农场" clearable @change="handleFarmChange">
            <el-option v-for="farm in farms" :key="farm.id" :label="farm.name" :value="farm.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="设备">
          <el-select v-model="filters.device_id" placeholder="选择设备" clearable>
            <el-option v-for="device in devices" :key="device.id" :label="device.name" :value="device.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="时间范围">
          <el-date-picker
            v-model="timeRange"
            type="datetimerange"
            range-separator="至"
            start-placeholder="开始时间"
            end-placeholder="结束时间"
            value-format="YYYY-MM-DD HH:mm:ss"
            :shortcuts="timeShortcuts"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :icon="Search" @click="fetchData">查询</el-button>
          <el-button :icon="Download" @click="handleExport">导出</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- Chart -->
    <el-card shadow="hover" class="chart-card">
      <template #header>
        <div class="card-header">
          <span>数据趋势</span>
          <el-radio-group v-model="chartMetric" size="small" @change="fetchChartData">
            <el-radio-button label="temperature">温度</el-radio-button>
            <el-radio-button label="humidity">湿度</el-radio-button>
            <el-radio-button label="soil_moisture">土壤湿度</el-radio-button>
            <el-radio-button label="light_intensity">光照</el-radio-button>
            <el-radio-button label="co2">CO2</el-radio-button>
          </el-radio-group>
        </div>
      </template>
      <div ref="chartRef" class="chart-container"></div>
    </el-card>

    <!-- Statistics -->
    <el-card shadow="hover" class="stats-card">
      <template #header>
        <span>数据统计</span>
      </template>
      <el-row :gutter="20">
        <el-col :span="6">
          <el-statistic title="平均温度" :value="stats.avg_temperature" suffix="°C" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="平均湿度" :value="stats.avg_humidity" suffix="%" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="温度范围" :value="`${stats.min_temperature || '-'} ~ ${stats.max_temperature || '-'}`" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="湿度范围" :value="`${stats.min_humidity || '-'} ~ ${stats.max_humidity || '-'}`" />
        </el-col>
      </el-row>
    </el-card>

    <!-- Data table -->
    <el-card shadow="hover" class="table-card">
      <template #header>
        <span>历史数据记录</span>
      </template>
      <el-table :data="tableData" v-loading="loading" stripe>
        <el-table-column prop="recorded_at" label="记录时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.recorded_at) }}
          </template>
        </el-table-column>
        <el-table-column prop="temperature" label="温度(°C)" width="100">
          <template #default="{ row }">{{ row.temperature ?? '-' }}</template>
        </el-table-column>
        <el-table-column prop="humidity" label="湿度(%)" width="100">
          <template #default="{ row }">{{ row.humidity ?? '-' }}</template>
        </el-table-column>
        <el-table-column prop="soil_moisture" label="土壤湿度(%)" width="120">
          <template #default="{ row }">{{ row.soil_moisture ?? '-' }}</template>
        </el-table-column>
        <el-table-column prop="soil_ph" label="土壤PH" width="100">
          <template #default="{ row }">{{ row.soil_ph ?? '-' }}</template>
        </el-table-column>
        <el-table-column prop="light_intensity" label="光照(lux)" width="120">
          <template #default="{ row }">{{ row.light_intensity ?? '-' }}</template>
        </el-table-column>
        <el-table-column prop="co2" label="CO2(ppm)" width="120">
          <template #default="{ row }">{{ row.co2 ?? '-' }}</template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[20, 50, 100, 200]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="fetchData"
        @current-change="fetchData"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, onUnmounted, watch } from 'vue'
import * as echarts from 'echarts'
import { Search, Download } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { sensorApi, deviceApi, type Device } from '@/api'
import { useFarmStore } from '@/stores'
import { formatDate } from '@/utils'

const farmStore = useFarmStore()

const loading = ref(false)
const chartRef = ref<HTMLElement>()
const chartMetric = ref('temperature')
let chart: echarts.ECharts | null = null

const farms = ref<any[]>([])
const devices = ref<Device[]>([])
const tableData = ref<any[]>([])
const timeRange = ref<string[]>([])

const filters = reactive({
  farm_id: undefined as number | undefined,
  device_id: undefined as number | undefined,
})

const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0,
})

const stats = ref({
  avg_temperature: null as number | null,
  avg_humidity: null as number | null,
  min_temperature: null as number | null,
  max_temperature: null as number | null,
  min_humidity: null as number | null,
  max_humidity: null as number | null,
})

const timeShortcuts = [
  {
    text: '最近1小时',
    value: () => {
      const end = new Date()
      const start = new Date()
      start.setTime(start.getTime() - 3600 * 1000)
      return [start, end]
    },
  },
  {
    text: '最近24小时',
    value: () => {
      const end = new Date()
      const start = new Date()
      start.setTime(start.getTime() - 3600 * 1000 * 24)
      return [start, end]
    },
  },
  {
    text: '最近7天',
    value: () => {
      const end = new Date()
      const start = new Date()
      start.setTime(start.getTime() - 3600 * 1000 * 24 * 7)
      return [start, end]
    },
  },
  {
    text: '最近30天',
    value: () => {
      const end = new Date()
      const start = new Date()
      start.setTime(start.getTime() - 3600 * 1000 * 24 * 30)
      return [start, end]
    },
  },
]

async function handleFarmChange() {
  filters.device_id = undefined
  if (filters.farm_id) {
    const res = await deviceApi.getDevices({ farm_id: filters.farm_id, limit: 100 })
    devices.value = res.items
  } else {
    devices.value = []
  }
}

async function fetchData() {
  loading.value = true
  try {
    const params: any = {
      skip: (pagination.page - 1) * pagination.pageSize,
      limit: pagination.pageSize,
    }

    if (filters.farm_id) params.farm_id = filters.farm_id
    if (filters.device_id) params.device_id = filters.device_id
    if (timeRange.value && timeRange.value.length === 2) {
      params.start_time = timeRange.value[0]
      params.end_time = timeRange.value[1]
    }

    const response = await sensorApi.getHistoryData(params)
    tableData.value = response.items
    pagination.total = response.total

    // Fetch statistics
    if (filters.farm_id) {
      stats.value = await sensorApi.getStats(
        filters.farm_id,
        params.start_time,
        params.end_time
      )
    }
  } catch (error) {
    console.error('Failed to fetch data:', error)
  } finally {
    loading.value = false
  }
}

async function fetchChartData() {
  if (!filters.device_id || !chartRef.value) return

  try {
    const params: any = { metric: chartMetric.value }
    if (timeRange.value && timeRange.value.length === 2) {
      params.start_time = timeRange.value[0]
      params.end_time = timeRange.value[1]
    }

    const response = await sensorApi.getTimeseries(filters.device_id, chartMetric.value, params.start_time, params.end_time)

    if (!chart) {
      chart = echarts.init(chartRef.value)
    }

    const option = {
      tooltip: { trigger: 'axis' },
      xAxis: {
        type: 'category',
        data: response.data.map((d) => formatDate(d.time, 'MM-DD HH:mm')),
        axisLabel: { rotate: 45 },
      },
      yAxis: { type: 'value', name: response.unit || '' },
      dataZoom: [
        { type: 'inside', start: 0, end: 100 },
        { type: 'slider', start: 0, end: 100 },
      ],
      series: [{
        type: 'line',
        data: response.data.map((d) => d.value),
        smooth: true,
        areaStyle: { opacity: 0.3 },
      }],
    }

    chart.setOption(option)
  } catch (error) {
    console.error('Failed to fetch chart data:', error)
  }
}

function handleExport() {
  if (!tableData.value.length) {
    ElMessage.warning('暂无数据可导出')
    return
  }

  const headers = ['记录时间', '温度(°C)', '湿度(%)', '土壤湿度(%)', '土壤PH', '光照(lux)', 'CO2(ppm)']
  const rows = tableData.value.map((row) => [
    formatDate(row.recorded_at),
    row.temperature ?? '',
    row.humidity ?? '',
    row.soil_moisture ?? '',
    row.soil_ph ?? '',
    row.light_intensity ?? '',
    row.co2 ?? '',
  ])

  const csvContent = [headers.join(','), ...rows.map((r) => r.join(','))].join('\n')
  const blob = new Blob(['\ufeff' + csvContent], { type: 'text/csv;charset=utf-8;' })
  const link = document.createElement('a')
  link.href = URL.createObjectURL(blob)
  link.download = `sensor_data_${new Date().toISOString().slice(0, 10)}.csv`
  link.click()

  ElMessage.success('导出成功')
}

watch(filters, () => {
  pagination.page = 1
}, { deep: true })

onMounted(async () => {
  farms.value = farmStore.farms
  await fetchData()
})

onUnmounted(() => {
  if (chart) {
    chart.dispose()
  }
})
</script>

<style scoped lang="scss">
.history-data {
  .filter-card {
    margin-bottom: 20px;
  }

  .chart-card {
    margin-bottom: 20px;

    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
    }

    .chart-container {
      height: 350px;
    }
  }

  .stats-card {
    margin-bottom: 20px;
  }

  .table-card {
    // Table styles
  }
}
</style>
