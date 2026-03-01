<template>
  <div class="login-container">
    <!-- Background Decoration -->
    <div class="bg-decoration">
      <div class="bg-circle bg-circle-1"></div>
      <div class="bg-circle bg-circle-2"></div>
      <div class="bg-circle bg-circle-3"></div>
      <div class="bg-pattern"></div>
    </div>

    <!-- Left Side - Branding -->
    <div class="login-left">
      <div class="brand-content">
        <div class="brand-logo animate-fade-in">
          <svg viewBox="0 0 60 60" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M30 6C18 6 9 18 9 30C9 42 18 54 30 54C33 54 36 53.25 39 51.75C33 49.5 27 42 27 30C27 18 33 10.5 39 8.25C36 6.75 33 6 30 6Z" fill="currentColor" opacity="0.3"/>
            <path d="M39 12C30 12 24 19.5 24 30C24 40.5 30 48 39 51C42 51 45 49.5 48 46.5C42 43.5 39 34.5 39 30C39 25.5 42 19.5 48 16.5C45 13.5 42 12 39 12Z" fill="currentColor"/>
          </svg>
        </div>

        <h1 class="brand-title animate-fade-in stagger-1">智慧农业</h1>
        <p class="brand-subtitle animate-fade-in stagger-2">Smart Agriculture Management System</p>

        <div class="features animate-fade-in stagger-3">
          <div class="feature-item">
            <div class="feature-icon">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M12 2.69l5.66 5.66a8 8 0 1 1-11.31 0z"/>
              </svg>
            </div>
            <div class="feature-text">
              <h4>智能灌溉</h4>
              <p>基于AI的精准灌溉决策</p>
            </div>
          </div>

          <div class="feature-item">
            <div class="feature-icon">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M22 12h-4l-3 9L9 3l-3 9H2"/>
              </svg>
            </div>
            <div class="feature-text">
              <h4>实时监测</h4>
              <p>全方位环境数据监控</p>
            </div>
          </div>

          <div class="feature-item">
            <div class="feature-icon">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M12 2L2 7l10 5 10-5-10-5z"/>
                <path d="M2 17l10 5 10-5"/>
                <path d="M2 12l10 5 10-5"/>
              </svg>
            </div>
            <div class="feature-text">
              <h4>AI决策</h4>
              <p>智能化农业生产建议</p>
            </div>
          </div>
        </div>
      </div>

      <!-- Floating Elements -->
      <div class="floating-elements">
        <div class="floating-leaf leaf-1"></div>
        <div class="floating-leaf leaf-2"></div>
        <div class="floating-leaf leaf-3"></div>
      </div>
    </div>

    <!-- Right Side - Login Form -->
    <div class="login-right">
      <div class="login-box animate-slide-up">
        <div class="login-header">
          <h2>{{ isRegister ? '注册账号' : '欢迎登录' }}</h2>
          <p>{{ isRegister ? '创建您的账号' : '请输入您的账号信息' }}</p>
        </div>

        <el-form
          ref="formRef"
          :model="form"
          :rules="rules"
          class="login-form"
          @keyup.enter="handleSubmit"
        >
          <el-form-item prop="username">
            <div class="input-wrapper">
              <label class="input-label">用户名</label>
              <el-input
                v-model="form.username"
                placeholder="请输入用户名"
                size="large"
                class="custom-input"
              >
                <template #prefix>
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
                    <circle cx="12" cy="7" r="4"/>
                  </svg>
                </template>
              </el-input>
            </div>
          </el-form-item>

          <el-form-item v-if="isRegister" prop="email">
            <div class="input-wrapper">
              <label class="input-label">邮箱</label>
              <el-input
                v-model="form.email"
                placeholder="请输入邮箱"
                size="large"
                class="custom-input"
              >
                <template #prefix>
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/>
                    <polyline points="22,6 12,13 2,6"/>
                  </svg>
                </template>
              </el-input>
            </div>
          </el-form-item>

          <el-form-item prop="password">
            <div class="input-wrapper">
              <label class="input-label">密码</label>
              <el-input
                v-model="form.password"
                type="password"
                placeholder="请输入密码"
                size="large"
                show-password
                class="custom-input"
              >
                <template #prefix>
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
                    <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
                  </svg>
                </template>
              </el-input>
            </div>
          </el-form-item>

          <el-form-item v-if="isRegister" prop="confirmPassword">
            <div class="input-wrapper">
              <label class="input-label">确认密码</label>
              <el-input
                v-model="form.confirmPassword"
                type="password"
                placeholder="请再次输入密码"
                size="large"
                show-password
                class="custom-input"
              >
                <template #prefix>
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
                    <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
                  </svg>
                </template>
              </el-input>
            </div>
          </el-form-item>

          <el-form-item>
            <el-button
              type="primary"
              size="large"
              :loading="loading"
              class="login-btn"
              @click="handleSubmit"
            >
              <span v-if="!loading">{{ isRegister ? '注 册' : '登 录' }}</span>
              <span v-else>{{ isRegister ? '注册中...' : '登录中...' }}</span>
            </el-button>
          </el-form-item>
        </el-form>

        <div class="switch-mode">
          <span v-if="!isRegister">
            还没有账号？<a @click="toggleMode">立即注册</a>
          </span>
          <span v-else>
            已有账号？<a @click="toggleMode">返回登录</a>
          </span>
        </div>

        <div class="login-divider">
          <span>演示账号</span>
        </div>

        <div class="demo-account">
          <div class="account-card" @click="fillDemo">
            <div class="account-icon">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
                <circle cx="12" cy="7" r="4"/>
              </svg>
            </div>
            <div class="account-info">
              <span class="account-name">管理员账号</span>
              <span class="account-credentials">admin / admin123</span>
            </div>
            <div class="account-action">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="9 18 15 12 9 6"/>
              </svg>
            </div>
          </div>
        </div>

        <div class="login-footer">
          <p>智慧农业管理系统 v1.0</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { useUserStore } from '@/stores'
import { authApi } from '@/api/auth'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const formRef = ref<FormInstance>()
const loading = ref(false)
const isRegister = ref(false)

const form = reactive({
  username: '',
  email: '',
  password: '',
  confirmPassword: '',
})

const validateConfirmPassword = (_rule: any, value: string, callback: any) => {
  if (isRegister.value && value !== form.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const rules = computed<FormRules>(() => ({
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度在 3 到 20 个字符', trigger: 'blur' }
  ],
  email: [
    { required: isRegister.value, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱地址', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于 6 个字符', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: isRegister.value, message: '请再次输入密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ],
}))

function toggleMode() {
  isRegister.value = !isRegister.value
  formRef.value?.resetFields()
}

function fillDemo() {
  form.username = 'admin'
  form.password = 'admin123'
}

async function handleSubmit() {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (!valid) return

    loading.value = true
    try {
      if (isRegister.value) {
        // Register
        await authApi.register({
          username: form.username,
          email: form.email,
          password: form.password,
        })
        ElMessage.success('注册成功，请登录')
        isRegister.value = false
        formRef.value?.resetFields()
      } else {
        // Login
        await userStore.login({
          username: form.username,
          password: form.password,
        })
        ElMessage.success('登录成功')

        const redirect = (route.query.redirect as string) || '/dashboard'
        router.push(redirect)
      }
    } catch (error: any) {
      ElMessage.error(error.response?.data?.detail || (isRegister.value ? '注册失败' : '登录失败'))
    } finally {
      loading.value = false
    }
  })
}
</script>

<style scoped lang="scss">
@import '@/assets/styles/variables';

.login-container {
  display: flex;
  min-height: 100vh;
  position: relative;
  overflow: hidden;
  background: linear-gradient(135deg, $color-primary-50 0%, #fff 50%, $color-accent-50 100%);
}

// ==================== Background Decoration ====================

.bg-decoration {
  position: absolute;
  inset: 0;
  overflow: hidden;
  pointer-events: none;
}

.bg-circle {
  position: absolute;
  border-radius: $radius-full;
  opacity: 0.1;

  &.bg-circle-1 {
    width: 600px;
    height: 600px;
    background: $color-primary-400;
    top: -200px;
    right: -100px;
    animation: float 20s ease-in-out infinite;
  }

  &.bg-circle-2 {
    width: 400px;
    height: 400px;
    background: $color-accent-400;
    bottom: -100px;
    left: -100px;
    animation: float 15s ease-in-out infinite;
    animation-delay: -5s;
  }

  &.bg-circle-3 {
    width: 300px;
    height: 300px;
    background: $color-sky-400;
    top: 50%;
    left: 30%;
    animation: float 18s ease-in-out infinite;
    animation-delay: -10s;
  }
}

.bg-pattern {
  position: absolute;
  inset: 0;
  background-image: url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23359658' fill-opacity='0.03'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E");
}

// ==================== Left Side ====================

.login-left {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: $space-16;
  position: relative;
  z-index: 1;

  @media (max-width: 1024px) {
    display: none;
  }
}

.brand-content {
  max-width: 480px;
}

.brand-logo {
  width: 80px;
  height: 80px;
  color: $color-primary-500;
  margin-bottom: $space-6;

  svg {
    width: 100%;
    height: 100%;
  }
}

.brand-title {
  font-family: $font-display;
  font-size: $text-5xl;
  font-weight: $font-bold;
  @include gradient-text($gradient-primary);
  margin: 0 0 $space-3 0;
}

.brand-subtitle {
  font-size: $text-lg;
  color: $color-neutral-500;
  margin: 0 0 $space-12 0;
}

.features {
  display: flex;
  flex-direction: column;
  gap: $space-5;
}

.feature-item {
  display: flex;
  align-items: center;
  gap: $space-4;
  padding: $space-4;
  background: rgba(255, 255, 255, 0.7);
  border-radius: $radius-xl;
  border: 1px solid rgba($color-primary-200, 0.3);
  backdrop-filter: blur(8px);
  transition: all $transition-base;

  &:hover {
    transform: translateX(8px);
    background: rgba(255, 255, 255, 0.9);
    box-shadow: $shadow-lg;
  }
}

.feature-icon {
  width: 48px;
  height: 48px;
  background: $gradient-primary;
  border-radius: $radius-lg;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;

  svg {
    width: 24px;
    height: 24px;
    color: #fff;
  }
}

.feature-text {
  h4 {
    font-family: $font-display;
    font-size: $text-base;
    font-weight: $font-semibold;
    color: $color-neutral-800;
    margin: 0 0 $space-1 0;
  }

  p {
    font-size: $text-sm;
    color: $color-neutral-500;
    margin: 0;
  }
}

// Floating elements
.floating-elements {
  position: absolute;
  inset: 0;
  pointer-events: none;
}

.floating-leaf {
  position: absolute;
  width: 40px;
  height: 40px;
  background: $color-primary-400;
  border-radius: 0 50% 50% 50%;
  opacity: 0.1;
  animation: float-leaf 15s ease-in-out infinite;

  &.leaf-1 {
    top: 20%;
    left: 10%;
    animation-delay: 0s;
  }

  &.leaf-2 {
    top: 60%;
    left: 80%;
    animation-delay: -5s;
    transform: rotate(45deg);
  }

  &.leaf-3 {
    top: 80%;
    left: 20%;
    animation-delay: -10s;
    transform: rotate(90deg);
  }
}

@keyframes float-leaf {
  0%, 100% {
    transform: translateY(0) rotate(0deg);
  }
  50% {
    transform: translateY(-30px) rotate(15deg);
  }
}

// ==================== Right Side ====================

.login-right {
  width: 520px;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: $space-8;
  position: relative;
  z-index: 1;

  @media (max-width: 1024px) {
    width: 100%;
  }

  @media (max-width: 640px) {
    padding: $space-4;
  }
}

.login-box {
  width: 100%;
  max-width: 420px;
  padding: $space-10;
  background: #fff;
  border-radius: $radius-2xl;
  box-shadow: $shadow-2xl;

  @media (max-width: 640px) {
    padding: $space-6;
  }
}

.login-header {
  text-align: center;
  margin-bottom: $space-8;

  h2 {
    font-family: $font-display;
    font-size: $text-2xl;
    font-weight: $font-bold;
    color: $color-neutral-800;
    margin: 0 0 $space-2 0;
  }

  p {
    font-size: $text-sm;
    color: $color-neutral-500;
    margin: 0;
  }
}

.login-form {
  .input-wrapper {
    display: flex;
    flex-direction: column;
    gap: $space-2;
  }

  .input-label {
    font-size: $text-sm;
    font-weight: $font-medium;
    color: $color-neutral-700;
  }

  :deep(.el-input) {
    --el-input-border-radius: #{$radius-lg};

    .el-input__wrapper {
      padding: 0 $space-4;
      box-shadow: 0 0 0 1px $color-neutral-200;
      transition: all $transition-fast;

      &:hover {
        box-shadow: 0 0 0 1px $color-primary-300;
      }

      &.is-focus {
        box-shadow: 0 0 0 2px $color-primary-200 !important;
      }
    }

    .el-input__prefix {
      color: $color-neutral-400;

      svg {
        width: 18px;
        height: 18px;
      }
    }
  }

  :deep(.el-form-item) {
    margin-bottom: $space-5;
  }

  :deep(.el-form-item__error) {
    padding-top: $space-1;
  }
}

.login-btn {
  width: 100%;
  height: 48px;
  font-size: $text-base;
  font-weight: $font-semibold;
  border-radius: $radius-lg;
  background: $gradient-primary;
  border: none;
  transition: all $transition-base;

  &:hover {
    transform: translateY(-2px);
    box-shadow: $shadow-glow;
  }

  &:active {
    transform: translateY(0);
  }
}

.switch-mode {
  text-align: center;
  margin-bottom: $space-4;

  span {
    font-size: $text-sm;
    color: $color-neutral-500;
  }

  a {
    color: $color-primary-500;
    cursor: pointer;
    font-weight: $font-medium;
    transition: color $transition-fast;

    &:hover {
      color: $color-primary-600;
    }
  }
}

.login-divider {
  display: flex;
  align-items: center;
  margin: $space-6 0;

  &::before,
  &::after {
    content: '';
    flex: 1;
    height: 1px;
    background: $color-neutral-200;
  }

  span {
    padding: 0 $space-4;
    font-size: $text-xs;
    color: $color-neutral-400;
  }
}

.demo-account {
  margin-bottom: $space-6;
}

.account-card {
  display: flex;
  align-items: center;
  gap: $space-3;
  padding: $space-3 $space-4;
  background: $color-neutral-50;
  border-radius: $radius-lg;
  border: 1px solid $color-neutral-200;
  cursor: pointer;
  transition: all $transition-fast;

  &:hover {
    background: $color-primary-50;
    border-color: $color-primary-200;

    .account-action svg {
      transform: translateX(4px);
    }
  }
}

.account-icon {
  width: 40px;
  height: 40px;
  background: $gradient-primary;
  border-radius: $radius-lg;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;

  svg {
    width: 20px;
    height: 20px;
    color: #fff;
  }
}

.account-info {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.account-name {
  font-size: $text-sm;
  font-weight: $font-medium;
  color: $color-neutral-800;
}

.account-credentials {
  font-size: $text-xs;
  color: $color-neutral-500;
  font-family: $font-mono;
}

.account-action {
  color: $color-primary-500;

  svg {
    width: 20px;
    height: 20px;
    transition: transform $transition-fast;
  }
}

.login-footer {
  text-align: center;

  p {
    font-size: $text-xs;
    color: $color-neutral-400;
    margin: 0;
  }
}

// ==================== Animations ====================

@keyframes float {
  0%, 100% {
    transform: translateY(0) rotate(0deg);
  }
  50% {
    transform: translateY(-20px) rotate(5deg);
  }
}
</style>
