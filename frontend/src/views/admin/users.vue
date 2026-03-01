<template>
  <div class="admin-users">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>用户管理</span>
        </div>
      </template>

      <!-- 搜索和过滤 -->
      <el-form :inline="true" :model="filters" class="filter-form">
        <el-form-item label="搜索">
          <el-input
            v-model="filters.search"
            placeholder="用户名/邮箱/姓名"
            clearable
            @change="fetchUsers"
          />
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="filters.role" placeholder="全部" clearable @change="fetchUsers">
            <el-option label="超级管理员" value="superadmin" />
            <el-option label="管理员" value="admin" />
            <el-option label="农场管理员" value="manager" />
            <el-option label="普通用户" value="user" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="filters.is_active" placeholder="全部" clearable @change="fetchUsers">
            <el-option label="启用" :value="true" />
            <el-option label="禁用" :value="false" />
          </el-select>
        </el-form-item>
      </el-form>

      <!-- 用户列表 -->
      <el-table :data="users" v-loading="loading" border>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="username" label="用户名" width="120" />
        <el-table-column prop="email" label="邮箱" width="200" />
        <el-table-column prop="full_name" label="姓名" width="120" />
        <el-table-column prop="phone" label="电话" width="150" />
        <el-table-column label="角色" width="120">
          <template #default="{ row }">
            <el-tag :type="getRoleType(row.role)">
              {{ getRoleLabel(row.role) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'danger'">
              {{ row.is_active ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="250" fixed="right">
          <template #default="{ row }">
            <el-button
              size="small"
              type="primary"
              @click="showRoleDialog(row)"
              :disabled="isCurrentUser(row.id)"
            >
              修改角色
            </el-button>
            <el-button
              size="small"
              :type="row.is_active ? 'danger' : 'success'"
              @click="handleToggleStatus(row)"
              :disabled="isCurrentUser(row.id)"
            >
              {{ row.is_active ? '禁用' : '启用' }}
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :page-sizes="[10, 20, 50, 100]"
        :total="pagination.total"
        layout="total, sizes, prev, pager, next"
        @size-change="fetchUsers"
        @current-change="fetchUsers"
        style="margin-top: 20px"
      />
    </el-card>

    <!-- 修改角色对话框 -->
    <el-dialog v-model="roleDialogVisible" title="修改用户角色" width="400px">
      <el-form :model="roleForm" label-width="80px">
        <el-form-item label="用户名">
          <el-input :model-value="currentUser?.username" disabled />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input :model-value="currentUser?.email" disabled />
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="roleForm.role">
            <el-option label="超级管理员" value="superadmin" />
            <el-option label="管理员" value="admin" />
            <el-option label="农场管理员" value="manager" />
            <el-option label="普通用户" value="user" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="roleDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleUpdateRole" :loading="roleLoading">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getAllUsers, updateUserRole, updateUserStatus } from '@/api/admin'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const loading = ref(false)
const users = ref<any[]>([])
const roleDialogVisible = ref(false)
const roleLoading = ref(false)
const currentUser = ref<any>(null)

const filters = reactive({
  search: '',
  role: '',
  is_active: undefined as boolean | undefined
})

const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const roleForm = reactive({
  role: ''
})

const fetchUsers = async () => {
  loading.value = true
  try {
    const result = await getAllUsers({
      skip: (pagination.page - 1) * pagination.pageSize,
      limit: pagination.pageSize,
      search: filters.search || undefined,
      role: filters.role || undefined,
      is_active: filters.is_active
    })
    users.value = result.items
    pagination.total = result.total
  } catch (error) {
    ElMessage.error('获取用户列表失败')
  } finally {
    loading.value = false
  }
}

const showRoleDialog = (user: any) => {
  currentUser.value = user
  roleForm.role = user.role
  roleDialogVisible.value = true
}

const handleUpdateRole = async () => {
  roleLoading.value = true
  try {
    await updateUserRole(currentUser.value.id, roleForm.role)
    ElMessage.success('用户角色已更新')
    roleDialogVisible.value = false
    fetchUsers()
  } catch (error) {
    ElMessage.error('更新角色失败')
  } finally {
    roleLoading.value = false
  }
}

const handleToggleStatus = async (user: any) => {
  try {
    await ElMessageBox.confirm(
      `确定要${user.is_active ? '禁用' : '启用'}用户 "${user.username}" 吗？`,
      '确认操作',
      { type: 'warning' }
    )
    await updateUserStatus(user.id, !user.is_active)
    ElMessage.success(`用户已${user.is_active ? '禁用' : '启用'}`)
    fetchUsers()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

const isCurrentUser = (userId: number) => {
  return userStore.user?.id === userId
}

const getRoleLabel = (role: string) => {
  const map: Record<string, string> = {
    superadmin: '超级管理员',
    admin: '管理员',
    manager: '农场管理员',
    user: '普通用户'
  }
  return map[role] || role
}

const getRoleType = (role: string) => {
  const map: Record<string, any> = {
    superadmin: 'danger',
    admin: 'warning',
    manager: 'primary',
    user: 'info'
  }
  return map[role] || 'info'
}

const formatDate = (date: string) => {
  if (!date) return '-'
  return new Date(date).toLocaleString('zh-CN')
}

onMounted(() => {
  fetchUsers()
})
</script>

<style scoped lang="scss">
.admin-users {
  .filter-form {
    margin-bottom: 20px;
  }

  .card-header {
    font-size: 18px;
    font-weight: bold;
  }
}
</style>
