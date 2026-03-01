<template>
  <div class="layout-container">
    <!-- Sidebar -->
    <aside class="sidebar" :class="{ collapsed: isCollapsed }">
      <!-- Logo -->
      <div class="logo">
        <div class="logo-icon">
          <svg viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M20 4C12 4 6 12 6 20C6 28 12 36 20 36C22 36 24 35.5 26 34.5C22 33 18 28 18 20C18 12 22 7 26 5.5C24 4.5 22 4 20 4Z" fill="currentColor" opacity="0.3"/>
            <path d="M26 8C20 8 16 13 16 20C16 27 20 32 26 32C28 32 30 31 32 29C28 27 26 23 26 20C26 17 28 13 32 11C30 9 28 8 26 8Z" fill="currentColor"/>
          </svg>
        </div>
        <transition name="fade">
          <span v-if="!isCollapsed" class="logo-text">智慧农业</span>
        </transition>
      </div>

      <!-- Menu -->
      <nav class="nav-menu">
        <el-menu
          :default-active="activeMenu"
          :collapse="isCollapsed"
          router
          class="sidebar-menu"
        >
          <el-menu-item index="/dashboard" class="menu-item">
            <el-icon><Odometer /></el-icon>
            <template #title>仪表盘</template>
          </el-menu-item>

          <el-sub-menu index="monitor" class="sub-menu">
            <template #title>
              <el-icon><Monitor /></el-icon>
              <span>环境监测</span>
            </template>
            <el-menu-item index="/monitor/realtime">实时监测</el-menu-item>
            <el-menu-item index="/monitor/history">历史数据</el-menu-item>
          </el-sub-menu>

          <el-sub-menu index="device" class="sub-menu">
            <template #title>
              <el-icon><Cpu /></el-icon>
              <span>设备管理</span>
            </template>
            <el-menu-item index="/device/list">设备列表</el-menu-item>
            <el-menu-item index="/device/control">设备控制</el-menu-item>
          </el-sub-menu>

          <el-menu-item index="/farm" class="menu-item">
            <el-icon><OfficeBuilding /></el-icon>
            <template #title>农场管理</template>
          </el-menu-item>

          <el-menu-item index="/crop" class="menu-item">
            <el-icon><Grape /></el-icon>
            <template #title>作物管理</template>
          </el-menu-item>

          <el-sub-menu index="alert" class="sub-menu">
            <template #title>
              <el-icon><Bell /></el-icon>
              <span>预警管理</span>
            </template>
            <el-menu-item index="/alert/list">预警列表</el-menu-item>
            <el-menu-item index="/alert/threshold">预警阈值</el-menu-item>
          </el-sub-menu>

          <el-menu-item index="/ai-decision" class="menu-item menu-item-ai">
            <el-icon><MagicStick /></el-icon>
            <template #title>AI决策</template>
          </el-menu-item>

          <!-- Superadmin Menu -->
          <el-sub-menu v-if="userStore.userRole === 'superadmin'" index="admin" class="sub-menu">
            <template #title>
              <el-icon><Setting /></el-icon>
              <span>系统管理</span>
            </template>
            <el-menu-item index="/admin/dashboard">管理仪表盘</el-menu-item>
            <el-menu-item index="/admin/users">用户管理</el-menu-item>
          </el-sub-menu>
        </el-menu>
      </nav>

      <!-- Bottom Section -->
      <div class="sidebar-bottom">
        <router-link to="/user" class="sidebar-link">
          <el-icon><User /></el-icon>
          <span class="link-text">个人中心</span>
        </router-link>
      </div>
    </aside>

    <!-- Main Container -->
    <div class="main-container">
      <!-- Header -->
      <header class="header">
        <div class="header-left">
          <!-- Collapse Button -->
          <button class="collapse-btn" @click="isCollapsed = !isCollapsed">
            <el-icon :size="20">
              <Fold v-if="!isCollapsed" />
              <Expand v-else />
            </el-icon>
          </button>

          <!-- Breadcrumb -->
          <el-breadcrumb separator="/" class="breadcrumb">
            <el-breadcrumb-item :to="{ path: '/' }">
              <el-icon><HomeFilled /></el-icon>
            </el-breadcrumb-item>
            <el-breadcrumb-item v-if="currentRoute?.meta?.title">
              {{ currentRoute.meta.title }}
            </el-breadcrumb-item>
          </el-breadcrumb>
        </div>

        <div class="header-right">
          <!-- Farm Selector -->
          <div class="farm-selector">
            <el-icon class="selector-icon"><OfficeBuilding /></el-icon>
            <el-select
              v-model="selectedFarmId"
              placeholder="选择农场"
              size="default"
              class="selector-input"
              @change="handleFarmChange"
            >
              <el-option
                v-for="farm in farms"
                :key="farm.id"
                :label="farm.name"
                :value="farm.id"
              />
            </el-select>
          </div>

          <!-- Quick Actions -->
          <div class="quick-actions">
            <el-badge :value="alertCount" :hidden="alertCount === 0" :max="99">
              <button class="action-btn" @click="$router.push('/alert/list')">
                <el-icon><Bell /></el-icon>
              </button>
            </el-badge>
          </div>

          <!-- User Menu -->
          <el-dropdown trigger="click" @command="handleCommand" class="user-dropdown">
            <div class="user-info">
              <el-avatar :size="36" class="user-avatar">
                {{ userName?.charAt(0)?.toUpperCase() }}
              </el-avatar>
              <div class="user-details">
                <span class="user-name">{{ userName }}</span>
                <span class="user-role">{{ userRoleLabel }}</span>
              </div>
              <el-icon class="dropdown-arrow"><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">
                  <el-icon><User /></el-icon>
                  个人中心
                </el-dropdown-item>
                <el-dropdown-item command="settings">
                  <el-icon><Setting /></el-icon>
                  系统设置
                </el-dropdown-item>
                <el-dropdown-item divided command="logout">
                  <el-icon><SwitchButton /></el-icon>
                  退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </header>

      <!-- Content -->
      <main class="content">
        <router-view v-slot="{ Component }">
          <transition name="page" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </main>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import {
  Odometer, Monitor, Cpu, OfficeBuilding, Grape, Bell,
  MagicStick, User, Fold, Expand, HomeFilled, Setting,
  SwitchButton, ArrowDown
} from '@element-plus/icons-vue'
import { useUserStore, useFarmStore } from '@/stores'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const farmStore = useFarmStore()

const isCollapsed = ref(false)
const alertCount = ref(0)

const activeMenu = computed(() => route.path)
const currentRoute = computed(() => route)
const userName = computed(() => userStore.userName)
const userRoleLabel = computed(() => {
  const role = userStore.userRole
  const roleLabels: Record<string, string> = {
    superadmin: '超级管理员',
    admin: '管理员',
    manager: '农场管理员',
    user: '用户'
  }
  return roleLabels[role] || '用户'
})
const farms = computed(() => farmStore.farms)
const selectedFarmId = computed({
  get: () => farmStore.currentFarm?.id,
  set: () => {}
})

function handleFarmChange(farmId: number) {
  farmStore.setCurrentFarmById(farmId)
}

function handleCommand(command: string) {
  if (command === 'profile') {
    router.push('/user')
  } else if (command === 'settings') {
    router.push('/user')
  } else if (command === 'logout') {
    userStore.logout()
    router.push('/login')
  }
}

onMounted(() => {
  farmStore.fetchAllFarms()
})
</script>

<style scoped lang="scss">
@import '@/assets/styles/variables';

.layout-container {
  display: flex;
  min-height: 100vh;
  background: $color-neutral-50;
}

// ==================== Sidebar ====================

.sidebar {
  width: $sidebar-width;
  background: $gradient-forest;
  display: flex;
  flex-direction: column;
  position: fixed;
  top: 0;
  left: 0;
  bottom: 0;
  z-index: $z-fixed;
  transition: width $transition-base;
  overflow: hidden;

  &::before {
    content: '';
    position: absolute;
    top: 0;
    right: 0;
    width: 1px;
    height: 100%;
    background: linear-gradient(180deg, rgba($color-accent-400, 0.3) 0%, transparent 100%);
  }

  &.collapsed {
    width: $sidebar-collapsed-width;

    .logo-text {
      display: none;
    }
  }
}

.logo {
  height: 72px;
  display: flex;
  align-items: center;
  padding: 0 $space-6;
  gap: $space-3;
  border-bottom: 1px solid rgba($color-primary-600, 0.3);

  .logo-icon {
    width: 36px;
    height: 36px;
    color: $color-accent-400;
    flex-shrink: 0;
  }

  .logo-text {
    font-family: $font-display;
    font-size: $text-xl;
    font-weight: $font-bold;
    color: #fff;
    white-space: nowrap;
  }
}

.nav-menu {
  flex: 1;
  overflow-y: auto;
  overflow-x: hidden;
  padding: $space-4 0;

  @include custom-scrollbar;
}

.sidebar-menu {
  background: transparent;
  border: none;
  width: 100%;

  :deep(.el-menu-item),
  :deep(.el-sub-menu__title) {
    height: 48px;
    line-height: 48px;
    margin: 2px $space-3;
    border-radius: $radius-lg;
    color: $color-neutral-300;
    transition: all $transition-fast;

    &:hover {
      background: rgba($color-primary-600, 0.3);
      color: #fff;
    }

    .el-icon {
      font-size: 18px;
      margin-right: $space-3;
      color: inherit;
    }

    span {
      font-size: $text-sm;
    }
  }

  :deep(.el-sub-menu__title .el-sub-menu__icon-arrow) {
    color: $color-neutral-400;
    font-size: 12px;
    margin-top: -2px;
  }

  :deep(.el-menu-item.is-active) {
    background: rgba($color-accent-400, 0.15);
    color: $color-accent-400;
    font-weight: $font-medium;

    .el-icon {
      color: $color-accent-400;
    }
  }

  :deep(.el-sub-menu.is-active > .el-sub-menu__title) {
    color: #fff;

    .el-icon {
      color: #fff;
    }
  }

  :deep(.el-sub-menu .el-menu) {
    background: rgba($color-primary-800, 0.5);
    border-radius: $radius-lg;
    margin: $space-1 0;
  }

  :deep(.el-sub-menu .el-menu-item) {
    padding-left: 56px !important;
    min-width: auto;
    margin: 2px $space-2;
    height: 42px;
    line-height: 42px;

    &:hover {
      background: rgba($color-primary-600, 0.3);
    }

    &.is-active {
      background: rgba($color-accent-400, 0.15);
      color: $color-accent-400;
    }
  }

  .menu-item-ai {
    :deep(.el-icon) {
      color: $color-accent-400;
    }
  }
}

.sidebar-bottom {
  padding: $space-4;
  border-top: 1px solid rgba($color-primary-600, 0.3);
}

.sidebar-link {
  display: flex;
  align-items: center;
  gap: $space-3;
  height: 48px;
  padding: 0 $space-4;
  border-radius: $radius-lg;
  color: $color-neutral-300;
  text-decoration: none;
  transition: all $transition-fast;

  &:hover {
    background: rgba($color-primary-600, 0.3);
    color: #fff;
  }

  &.router-link-active {
    background: rgba($color-accent-400, 0.15);
    color: $color-accent-400;
  }

  .el-icon {
    font-size: 18px;
  }

  .link-text {
    font-size: $text-sm;
  }
}

// ==================== Main Container ====================

.main-container {
  flex: 1;
  margin-left: $sidebar-width;
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  transition: margin-left $transition-base;
}

// ==================== Header ====================

.header {
  height: 72px;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(12px);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 $space-8;
  position: sticky;
  top: 0;
  z-index: $z-sticky;
  border-bottom: 1px solid $color-neutral-100;
  box-shadow: $shadow-sm;
}

.header-left {
  display: flex;
  align-items: center;
  gap: $space-4;
}

.collapse-btn {
  width: 40px;
  height: 40px;
  border-radius: $radius-lg;
  border: 1px solid $color-neutral-200;
  background: #fff;
  color: $color-neutral-600;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all $transition-fast;

  &:hover {
    border-color: $color-primary-300;
    color: $color-primary-500;
    background: $color-primary-50;
  }
}

.breadcrumb {
  :deep(.el-breadcrumb__item) {
    .el-breadcrumb__inner {
      display: flex;
      align-items: center;
      gap: $space-1;
      color: $color-neutral-500;
      font-weight: $font-medium;

      &.is-link:hover {
        color: $color-primary-500;
      }
    }

    &:last-child .el-breadcrumb__inner {
      color: $color-neutral-800;
    }
  }
}

.header-right {
  display: flex;
  align-items: center;
  gap: $space-6;
}

.farm-selector {
  display: flex;
  align-items: center;
  gap: $space-2;
  padding: $space-2 $space-4;
  background: $color-neutral-50;
  border-radius: $radius-lg;
  border: 1px solid $color-neutral-200;

  .selector-icon {
    color: $color-primary-500;
  }

  .selector-input {
    width: 140px;

    :deep(.el-input__wrapper) {
      background: transparent;
      box-shadow: none !important;
      padding: 0;
    }
  }
}

.quick-actions {
  display: flex;
  align-items: center;
  gap: $space-2;
}

.action-btn {
  width: 40px;
  height: 40px;
  border-radius: $radius-lg;
  border: 1px solid $color-neutral-200;
  background: #fff;
  color: $color-neutral-600;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all $transition-fast;

  &:hover {
    border-color: $color-primary-300;
    color: $color-primary-500;
    background: $color-primary-50;
  }
}

.user-dropdown {
  cursor: pointer;
}

.user-info {
  display: flex;
  align-items: center;
  gap: $space-3;
  padding: $space-2;
  border-radius: $radius-lg;
  transition: background $transition-fast;

  &:hover {
    background: $color-neutral-50;
  }
}

.user-avatar {
  background: $gradient-nature;
  color: #fff;
  font-weight: $font-semibold;
  font-size: $text-sm;
}

.user-details {
  display: flex;
  flex-direction: column;

  .user-name {
    font-weight: $font-medium;
    color: $color-neutral-800;
    font-size: $text-sm;
  }

  .user-role {
    font-size: $text-xs;
    color: $color-neutral-500;
  }
}

.dropdown-arrow {
  color: $color-neutral-400;
  transition: transform $transition-fast;
}

// ==================== Content ====================

.content {
  flex: 1;
  padding: $space-6;
  overflow: auto;
}

// ==================== Transitions ====================

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

.page-enter-active,
.page-leave-active {
  transition: all 0.3s ease;
}

.page-enter-from {
  opacity: 0;
  transform: translateY(10px);
}

.page-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

// ==================== Responsive ====================

@include respond-to(lg) {
  .sidebar {
    width: $sidebar-collapsed-width;

    .logo-text,
    :deep(.el-sub-menu__title span),
    :deep(.el-menu-item span) {
      display: none;
    }
  }

  .main-container {
    margin-left: $sidebar-collapsed-width;
  }
}
</style>
