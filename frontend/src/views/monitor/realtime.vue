<template>
  <div class="realtime-monitor page-container">
    <!-- Page Header -->
    <div class="page-header animate-fade-in">
      <div class="header-content">
        <div class="header-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="10"/>
            <polyline points="12 6 12 12 16 14"/>
          </svg>
        </div>
        <div class="header-text">
          <h1>实时监测</h1>
          <p>查看农场环境传感器的实时数据</p>
        </div>
      </div>
      <div class="header-actions">
        <div class="farm-filter">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>
            <polyline points="9 22 9 12 15 12 15 22"/>
          </svg>
          <el-select
            v-model="selectedFarmId"
            placeholder="选择农场"
            class="farm-select"
            @change="fetchData"
          >
            <el-option
              v-for="farm in farms"
              :key="farm.id"
              :label="farm.name"
              :value="farm.id"
            />
          </el-select>
        </div>
        <button class="action-btn refresh-btn" @click="fetchData" :disabled="loading">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" :class="{ 'spinning': loading }">
            <path d="M21 2v6h-6"/>
            <path d="M3 12a9 9 0 0 1 15-6.7L21 8"/>
            <path d="M3 22v-6h6"/>
            <path d="M21 12a9 9 0 0 1-15 6.7L3 16"/>
          </svg>
          <span>刷新</span>
        </button>
        <div class="auto-refresh-toggle">
          <el-switch
            v-model="autoRefresh"
            active-color="#359658"
          />
          <span class="toggle-label">自动刷新</span>
        </div>
      </div>
    </div>

    <!-- Live Indicator -->
    <div class="live-status animate-slide-up" v-if="autoRefresh">
      <div class="live-badge">
        <span class="live-dot"></span>
        <span>实时更新中</span>
      </div>
      <span class="last-update">每10秒自动刷新</span>
    </div>

    <!-- Sensor Cards Grid -->
    <div class="sensor-grid animate-slide-up stagger-1">
      <div
        v-for="(item, index) in realtimeData"
        :key="item.device_id"
        class="sensor-card card-hover-lift"
        :style="{ animationDelay: `${index * 0.1}s` }"
      >
        <div class="card-header">
          <div class="device-info">
            <div class="device-icon" :class="`icon-${item.device_type}`">
              <component :is="getDeviceIcon(item.device_type)" />
            </div>
            <div class="device-meta">
              <h3 class="device-name">{{ item.device_name }}</h3>
              <span class="device-type">{{ deviceTypeLabels[item.device_type] }}</span>
            </div>
          </div>
          <div class="device-status" :class="`status-${item.device_status}`">
            <span class="status-dot"></span>
            <span>{{ deviceStatusLabels[item.device_status] }}</span>
          </div>
        </div>

        <div class="card-body">
          <div class="metrics-grid">
            <div class="metric-item" v-if="item.temperature !== null">
              <div class="metric-icon temperature">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M14 14.76V3.5a2.5 2.5 0 0 0-5 0v11.26a4.5 4.5 0 1 0 5 0z"/>
                </svg>
              </div>
              <div class="metric-content">
                <span class="metric-value">{{ item.temperature }}°C</span>
                <span class="metric-label">温度</span>
              </div>
            </div>

            <div class="metric-item" v-if="item.humidity !== null">
              <div class="metric-icon humidity">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M12 2.69l5.66 5.66a8 8 0 1 1-11.31 0z"/>
                </svg>
              </div>
              <div class="metric-content">
                <span class="metric-value">{{ item.humidity }}%</span>
                <span class="metric-label">湿度</span>
              </div>
            </div>

            <div class="metric-item" v-if="item.soil_moisture !== null">
              <div class="metric-icon soil">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
                </svg>
              </div>
              <div class="metric-content">
                <span class="metric-value">{{ item.soil_moisture }}%</span>
                <span class="metric-label">土壤湿度</span>
              </div>
            </div>

            <div class="metric-item" v-if="item.soil_ph !== null">
              <div class="metric-icon ph">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <circle cx="12" cy="12" r="10"/>
                  <path d="M12 16v-4"/>
                  <path d="M12 8h.01"/>
                </svg>
              </div>
              <div class="metric-content">
                <span class="metric-value">{{ item.soil_ph }}</span>
                <span class="metric-label">土壤PH</span>
              </div>
            </div>

            <div class="metric-item" v-if="item.light_intensity !== null">
              <div class="metric-icon light">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <circle cx="12" cy="12" r="5"/>
                  <line x1="12" y1="1" x2="12" y2="3"/>
                  <line x1="12" y1="21" x2="12" y2="23"/>
                  <line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/>
                  <line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/>
                  <line x1="1" y1="12" x2="3" y2="12"/>
                  <line x1="21" y1="12" x2="23" y2="12"/>
                  <line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/>
                  <line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/>
                </svg>
              </div>
              <div class="metric-content">
                <span class="metric-value">{{ item.light_intensity }} lux</span>
                <span class="metric-label">光照</span>
              </div>
            </div>

            <div class="metric-item" v-if="item.co2 !== null">
              <div class="metric-icon co2">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M8 12h.01"/>
                  <path d="M12 12h.01"/>
                  <path d="M16 12h.01"/>
                  <path d="M21 12c0 4.97-4.03 9-9 9s-9-4.03-9-9 4.03-9 9-9 9 4.03 9 9z"/>
                </svg>
              </div>
              <div class="metric-content">
                <span class="metric-value">{{ item.co2 }} ppm</span>
                <span class="metric-label">CO2</span>
              </div>
            </div>

            <div class="metric-item" v-if="item.wind_speed !== null">
              <div class="metric-icon wind">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M9.59 4.59A2 2 0 1 1 11 8H2m10.59 11.41A2 2 0 1 0 14 16H2m15.73-8.27A2.5 2.5 0 1 1 19.5 12H2"/>
                </svg>
              </div>
              <div class="metric-content">
                <span class="metric-value">{{ item.wind_speed }} m/s</span>
                <span class="metric-label">风速</span>
              </div>
            </div>

            <div class="metric-item" v-if="item.rainfall !== null">
              <div class="metric-icon rain">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M20 16.2A4.5 4.5 0 0 0 17.5 8h-1.8A7 7 0 1 0 4 14.9"/>
                  <path d="M16 14v6"/>
                  <path d="M8 14v6"/>
                  <path d="M12 16v6"/>
                </svg>
              </div>
              <div class="metric-content">
                <span class="metric-value">{{ item.rainfall }} mm</span>
                <span class="metric-label">雨量</span>
              </div>
            </div>
          </div>
        </div>

        <div class="card-footer">
          <div class="footer-item">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>
              <polyline points="9 22 9 12 15 12 15 22"/>
            </svg>
            <span>{{ item.farm_name }}</span>
          </div>
          <div class="footer-item">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="10"/>
              <polyline points="12 6 12 12 16 14"/>
            </svg>
            <span>{{ formatDate(item.recorded_at, 'HH:mm:ss') }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Empty State -->
    <div v-if="!realtimeData.length && !loading" class="empty-state animate-fade-in">
      <div class="empty-illustration">
        <svg viewBox="0 0 200 200" fill="none">
          <circle cx="100" cy="100" r="80" stroke="currentColor" stroke-width="2" stroke-dasharray="5,5"/>
          <path d="M100 60v40l20 20" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          <circle cx="100" cy="100" r="4" fill="currentColor"/>
        </svg>
      </div>
      <h3>暂无传感器数据</h3>
      <p>请检查设备连接状态或添加传感器设备</p>
      <button class="action-btn primary" @click="fetchData">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M21 2v6h-6"/>
          <path d="M3 12a9 9 0 0 1 15-6.7L21 8"/>
        </svg>
        <span>刷新数据</span>
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, h } from 'vue'
import { sensorApi, deviceTypeLabels, deviceStatusLabels } from '@/api'
import { useFarmStore } from '@/stores'
import { formatDate } from '@/utils'

const farmStore = useFarmStore()

const loading = ref(false)
const autoRefresh = ref(true)
const selectedFarmId = ref<number | undefined>()
const realtimeData = ref<any[]>([])
const farms = ref<any[]>([])

let refreshTimer: number | null = null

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
    light: () => h('svg', { viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'stroke-width': '2' }, [
      h('circle', { cx: '12', cy: '12', r: '5' }),
      h('line', { x1: '12', y1: '1', x2: '12', y2: '3' }),
      h('line', { x1: '12', y1: '21', x2: '12', y2: '23' })
    ]),
  }
  return icons[type] || icons.temperature
}

async function fetchData() {
  loading.value = true
  try {
    realtimeData.value = await sensorApi.getRealtimeData(selectedFarmId.value)
  } catch (error) {
    console.error('Failed to fetch realtime data:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  farms.value = farmStore.farms
  fetchData()

  refreshTimer = window.setInterval(() => {
    if (autoRefresh.value) {
      fetchData()
    }
  }, 10000)
})

onUnmounted(() => {
  if (refreshTimer) {
    clearInterval(refreshTimer)
  }
})
</script>

<style scoped lang="scss">
@import '@/assets/styles/variables';

.realtime-monitor {
  padding-bottom: $space-8;
}

// ==================== Page Header ====================

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: $space-6;
  flex-wrap: wrap;
  gap: $space-4;

  @media (max-width: 768px) {
    flex-direction: column;
    align-items: stretch;
  }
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

.header-actions {
  display: flex;
  align-items: center;
  gap: $space-4;
  flex-wrap: wrap;
}

.farm-filter {
  display: flex;
  align-items: center;
  gap: $space-2;
  padding: $space-2 $space-4;
  background: $color-neutral-50;
  border: 1px solid $color-neutral-200;
  border-radius: $radius-lg;

  svg {
    width: 18px;
    height: 18px;
    color: $color-primary-500;
  }

  .farm-select {
    width: 140px;

    :deep(.el-input__wrapper) {
      background: transparent;
      box-shadow: none !important;
      padding: 0;
    }
  }
}

.action-btn {
  display: flex;
  align-items: center;
  gap: $space-2;
  padding: $space-2 $space-4;
  border: 1px solid $color-neutral-200;
  background: #fff;
  border-radius: $radius-lg;
  color: $color-neutral-600;
  font-size: $text-sm;
  font-weight: $font-medium;
  cursor: pointer;
  transition: all $transition-fast;

  svg {
    width: 18px;
    height: 18px;
  }

  &:hover:not(:disabled) {
    border-color: $color-primary-300;
    color: $color-primary-500;
    background: $color-primary-50;
  }

  &:disabled {
    opacity: 0.6;
    cursor: not-allowed;
  }

  &.primary {
    background: $gradient-primary;
    border: none;
    color: #fff;

    &:hover {
      box-shadow: $shadow-glow;
    }
  }
}

.spinning {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.auto-refresh-toggle {
  display: flex;
  align-items: center;
  gap: $space-2;

  .toggle-label {
    font-size: $text-sm;
    color: $color-neutral-600;
  }
}

// ==================== Live Status ====================

.live-status {
  display: flex;
  align-items: center;
  gap: $space-4;
  margin-bottom: $space-6;
  padding: $space-3 $space-4;
  background: rgba($color-success, 0.1);
  border-radius: $radius-lg;
  border: 1px solid rgba($color-success, 0.2);
}

.live-badge {
  display: flex;
  align-items: center;
  gap: $space-2;
  font-size: $text-sm;
  font-weight: $font-medium;
  color: $color-success;
}

.live-dot {
  width: 8px;
  height: 8px;
  background: $color-success;
  border-radius: $radius-full;
  animation: pulse-glow 2s ease-in-out infinite;
}

.last-update {
  font-size: $text-xs;
  color: $color-neutral-500;
}

// ==================== Sensor Grid ====================

.sensor-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
  gap: $space-5;

  @media (max-width: 640px) {
    grid-template-columns: 1fr;
  }
}

.sensor-card {
  background: #fff;
  border-radius: $radius-xl;
  box-shadow: $shadow-md;
  overflow: hidden;
  animation: slide-up 0.3s ease-out forwards;
  opacity: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: $space-5;
  border-bottom: 1px solid $color-neutral-100;
}

.device-info {
  display: flex;
  align-items: center;
  gap: $space-3;
}

.device-icon {
  width: 44px;
  height: 44px;
  border-radius: $radius-lg;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;

  svg {
    width: 22px;
    height: 22px;
  }

  &.icon-temperature { background: linear-gradient(135deg, #e0a718 0%, #bf8d13 100%); }
  &.icon-humidity { background: linear-gradient(135deg, #3069b9 0%, #275595 100%); }
  &.icon-soil_moisture { background: $gradient-primary; }
  &.icon-light { background: linear-gradient(135deg, #f5a623 0%, #f76b1c 100%); }
}

.device-meta {
  .device-name {
    font-family: $font-display;
    font-size: $text-base;
    font-weight: $font-semibold;
    color: $color-neutral-800;
    margin: 0 0 $space-1 0;
  }

  .device-type {
    font-size: $text-xs;
    color: $color-neutral-500;
  }
}

.device-status {
  display: flex;
  align-items: center;
  gap: $space-2;
  padding: $space-1 $space-3;
  border-radius: $radius-full;
  font-size: $text-xs;
  font-weight: $font-medium;

  .status-dot {
    width: 6px;
    height: 6px;
    border-radius: $radius-full;
  }

  &.status-online {
    background: $color-success-light;
    color: $color-success;
    .status-dot { background: $color-success; }
  }

  &.status-offline {
    background: $color-neutral-100;
    color: $color-neutral-600;
    .status-dot { background: $color-neutral-400; }
  }

  &.status-fault {
    background: $color-danger-light;
    color: $color-danger;
    .status-dot { background: $color-danger; }
  }

  &.status-maintenance {
    background: $color-warning-light;
    color: darken($color-warning, 20%);
    .status-dot { background: $color-warning; }
  }
}

.card-body {
  padding: $space-5;
}

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: $space-3;
}

.metric-item {
  display: flex;
  align-items: center;
  gap: $space-3;
  padding: $space-3;
  background: $color-neutral-50;
  border-radius: $radius-lg;
}

.metric-icon {
  width: 36px;
  height: 36px;
  border-radius: $radius-md;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;

  svg {
    width: 18px;
    height: 18px;
  }

  &.temperature { background: rgba(#e0a718, 0.15); color: #e0a718; }
  &.humidity { background: rgba(#3069b9, 0.15); color: #3069b9; }
  &.soil { background: rgba($color-primary-500, 0.15); color: $color-primary-500; }
  &.ph { background: rgba(#9c27b0, 0.15); color: #9c27b0; }
  &.light { background: rgba(#f5a623, 0.15); color: #f5a623; }
  &.co2 { background: rgba(#00bcd4, 0.15); color: #00bcd4; }
  &.wind { background: rgba(#607d8b, 0.15); color: #607d8b; }
  &.rain { background: rgba(#2196f3, 0.15); color: #2196f3; }
}

.metric-content {
  display: flex;
  flex-direction: column;
}

.metric-value {
  font-family: $font-display;
  font-size: $text-lg;
  font-weight: $font-bold;
  color: $color-neutral-800;
  line-height: 1;
}

.metric-label {
  font-size: $text-xs;
  color: $color-neutral-500;
  margin-top: $space-1;
}

.card-footer {
  display: flex;
  justify-content: space-between;
  padding: $space-4 $space-5;
  background: $color-neutral-50;
  border-top: 1px solid $color-neutral-100;
}

.footer-item {
  display: flex;
  align-items: center;
  gap: $space-2;
  font-size: $text-xs;
  color: $color-neutral-500;

  svg {
    width: 14px;
    height: 14px;
    color: $color-neutral-400;
  }
}

// ==================== Empty State ====================

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: $space-16;
  text-align: center;
}

.empty-illustration {
  width: 160px;
  height: 160px;
  color: $color-neutral-300;
  margin-bottom: $space-6;

  svg {
    width: 100%;
    height: 100%;
  }
}

.empty-state {
  h3 {
    font-family: $font-display;
    font-size: $text-xl;
    font-weight: $font-semibold;
    color: $color-neutral-700;
    margin: 0 0 $space-2 0;
  }

  p {
    font-size: $text-base;
    color: $color-neutral-500;
    margin: 0 0 $space-6 0;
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
