<template>
  <div class="user-profile">
    <el-row :gutter="20">
      <!-- Profile card -->
      <el-col :span="8">
        <el-card shadow="hover">
          <div class="profile-header">
            <el-avatar :size="80" icon="User" />
            <h2>{{ user?.full_name || user?.username }}</h2>
            <p>@{{ user?.username }}</p>
            <el-tag>{{ roleLabels[user?.role || 'user'] }}</el-tag>
          </div>
          <el-divider />
          <div class="profile-info">
            <div class="info-item">
              <el-icon><Message /></el-icon>
              <span>{{ user?.email }}</span>
            </div>
            <div class="info-item">
              <el-icon><Phone /></el-icon>
              <span>{{ user?.phone || '未设置' }}</span>
            </div>
            <div class="info-item">
              <el-icon><Calendar /></el-icon>
              <span>注册于 {{ formatDate(user?.created_at) }}</span>
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- Edit forms -->
      <el-col :span="16">
        <el-card shadow="hover" class="form-card">
          <el-tabs v-model="activeTab">
            <!-- Basic info -->
            <el-tab-pane label="基本信息" name="info">
              <el-form ref="infoFormRef" :model="infoForm" :rules="infoRules" label-width="100px">
                <el-form-item label="用户名">
                  <el-input :model-value="user?.username" disabled />
                </el-form-item>
                <el-form-item label="邮箱" prop="email">
                  <el-input v-model="infoForm.email" />
                </el-form-item>
                <el-form-item label="姓名" prop="full_name">
                  <el-input v-model="infoForm.full_name" />
                </el-form-item>
                <el-form-item label="手机号" prop="phone">
                  <el-input v-model="infoForm.phone" />
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" :loading="infoLoading" @click="handleUpdateInfo">
                    保存修改
                  </el-button>
                </el-form-item>
              </el-form>
            </el-tab-pane>

            <!-- Change password -->
            <el-tab-pane label="修改密码" name="password">
              <el-form ref="pwdFormRef" :model="pwdForm" :rules="pwdRules" label-width="100px">
                <el-form-item label="当前密码" prop="old_password">
                  <el-input v-model="pwdForm.old_password" type="password" show-password />
                </el-form-item>
                <el-form-item label="新密码" prop="new_password">
                  <el-input v-model="pwdForm.new_password" type="password" show-password />
                </el-form-item>
                <el-form-item label="确认密码" prop="confirm_password">
                  <el-input v-model="pwdForm.confirm_password" type="password" show-password />
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" :loading="pwdLoading" @click="handleChangePassword">
                    修改密码
                  </el-button>
                </el-form-item>
              </el-form>
            </el-tab-pane>

            <!-- Preferences -->
            <el-tab-pane label="偏好设置" name="preferences">
              <el-form label-width="120px">
                <el-form-item label="通知设置">
                  <el-checkbox v-model="preferences.emailNotify">邮件通知</el-checkbox>
                  <el-checkbox v-model="preferences.smsNotify">短信通知</el-checkbox>
                  <el-checkbox v-model="preferences.wechatNotify">微信通知</el-checkbox>
                </el-form-item>
                <el-form-item label="预警提醒">
                  <el-checkbox v-model="preferences.alertWarning">警告级别</el-checkbox>
                  <el-checkbox v-model="preferences.alertError">错误级别</el-checkbox>
                  <el-checkbox v-model="preferences.alertCritical">严重级别</el-checkbox>
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" @click="handleSavePreferences">保存设置</el-button>
                </el-form-item>
              </el-form>
            </el-tab-pane>
          </el-tabs>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue'
import { Message, Phone, Calendar } from '@element-plus/icons-vue'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { useUserStore } from '@/stores'
import { formatDate } from '@/utils'

const userStore = useUserStore()

const user = computed(() => userStore.user)

const activeTab = ref('info')
const infoLoading = ref(false)
const pwdLoading = ref(false)
const infoFormRef = ref<FormInstance>()
const pwdFormRef = ref<FormInstance>()

const roleLabels: Record<string, string> = {
  admin: '管理员',
  manager: '经理',
  user: '普通用户',
}

const infoForm = reactive({
  email: '',
  full_name: '',
  phone: '',
})

const pwdForm = reactive({
  old_password: '',
  new_password: '',
  confirm_password: '',
})

const preferences = reactive({
  emailNotify: true,
  smsNotify: false,
  wechatNotify: false,
  alertWarning: true,
  alertError: true,
  alertCritical: true,
})

const infoRules: FormRules = {
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入有效的邮箱地址', trigger: 'blur' },
  ],
}

const pwdRules: FormRules = {
  old_password: [{ required: true, message: '请输入当前密码', trigger: 'blur' }],
  new_password: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码至少6个字符', trigger: 'blur' },
  ],
  confirm_password: [
    { required: true, message: '请确认新密码', trigger: 'blur' },
    {
      validator: (_rule, value, callback) => {
        if (value !== pwdForm.new_password) {
          callback(new Error('两次输入的密码不一致'))
        } else {
          callback()
        }
      },
      trigger: 'blur',
    },
  ],
}

function initForms() {
  if (user.value) {
    infoForm.email = user.value.email || ''
    infoForm.full_name = user.value.full_name || ''
    infoForm.phone = user.value.phone || ''
  }
}

async function handleUpdateInfo() {
  if (!infoFormRef.value) return

  await infoFormRef.value.validate(async (valid) => {
    if (!valid) return

    infoLoading.value = true
    try {
      await userStore.updateProfile(infoForm)
      ElMessage.success('信息更新成功')
    } catch (error: any) {
      ElMessage.error(error.response?.data?.detail || '更新失败')
    } finally {
      infoLoading.value = false
    }
  })
}

async function handleChangePassword() {
  if (!pwdFormRef.value) return

  await pwdFormRef.value.validate(async (valid) => {
    if (!valid) return

    pwdLoading.value = true
    try {
      await userStore.changePassword(pwdForm.old_password, pwdForm.new_password)
      ElMessage.success('密码修改成功')
      pwdForm.old_password = ''
      pwdForm.new_password = ''
      pwdForm.confirm_password = ''
    } catch (error: any) {
      ElMessage.error(error.response?.data?.detail || '修改失败')
    } finally {
      pwdLoading.value = false
    }
  })
}

function handleSavePreferences() {
  // Save to localStorage
  localStorage.setItem('user_preferences', JSON.stringify(preferences))
  ElMessage.success('设置已保存')
}

onMounted(() => {
  initForms()

  // Load preferences
  const saved = localStorage.getItem('user_preferences')
  if (saved) {
    Object.assign(preferences, JSON.parse(saved))
  }
})
</script>

<style scoped lang="scss">
.user-profile {
  .profile-header {
    text-align: center;
    padding: 20px 0;

    h2 {
      margin: 16px 0 4px;
    }

    p {
      color: #909399;
      margin-bottom: 8px;
    }
  }

  .profile-info {
    .info-item {
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 12px 0;
      border-bottom: 1px solid #f0f0f0;

      &:last-child {
        border-bottom: none;
      }

      .el-icon {
        color: #909399;
        font-size: 18px;
      }
    }
  }

  .form-card {
    min-height: 400px;
  }
}
</style>
