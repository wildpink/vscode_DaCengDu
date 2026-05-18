<template>
  <div class="system-settings">
    <div class="page-header">
      <h2 class="page-title">系统设置</h2>
    </div>

    <el-tabs v-model="activeTab">
      <!-- 个人信息 -->
      <el-tab-pane label="个人信息" name="profile">
        <div class="card">
          <el-descriptions title="用户信息" :column="2" border>
            <el-descriptions-item label="用户名">{{ userStore.username }}</el-descriptions-item>
            <el-descriptions-item label="真实姓名">{{ userStore.realName }}</el-descriptions-item>
            <el-descriptions-item label="角色">
              <el-tag v-if="userStore.isAdmin" type="danger">管理员</el-tag>
              <el-tag v-else type="primary">教师</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="状态">
              <el-tag type="success">正常</el-tag>
            </el-descriptions-item>
          </el-descriptions>
        </div>
      </el-tab-pane>

      <!-- 修改密码 -->
      <el-tab-pane label="修改密码" name="password">
        <div class="card form-wrapper">
          <el-form
            ref="passwordFormRef"
            :model="passwordForm"
            :rules="passwordRules"
            label-width="100px"
          >
            <el-form-item label="旧密码" prop="old_password">
              <el-input v-model="passwordForm.old_password" type="password" show-password />
            </el-form-item>
            <el-form-item label="新密码" prop="new_password">
              <el-input v-model="passwordForm.new_password" type="password" show-password />
            </el-form-item>
            <el-form-item label="确认密码" prop="new_password_confirm">
              <el-input v-model="passwordForm.new_password_confirm" type="password" show-password />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="passwordLoading" @click="handleChangePassword">
                修改密码
              </el-button>
            </el-form-item>
          </el-form>
        </div>
      </el-tab-pane>

      <!-- 系统日志 -->
      <el-tab-pane label="系统日志" name="logs">
        <div class="card">
          <div class="log-controls">
            <el-select v-model="logFilter.level" placeholder="日志级别" style="width: 120px">
              <el-option label="全部" value="" />
              <el-option label="错误" value="error" />
              <el-option label="警告" value="warn" />
              <el-option label="信息" value="info" />
              <el-option label="调试" value="debug" />
            </el-select>
            <el-select v-model="logFilter.module" placeholder="模块" style="width: 150px">
              <el-option label="全部" value="" />
              <el-option label="API" value="API" />
              <el-option label="业务操作" value="Business" />
              <el-option label="用户操作" value="UserAction" />
              <el-option label="路由" value="Router" />
            </el-select>
            <el-button @click="refreshLogs">刷新</el-button>
            <el-button @click="exportLogs">导出</el-button>
            <el-button @click="clearLogs" type="danger">清空</el-button>
          </div>

          <el-table :data="filteredLogs" size="small" max-height="500" style="width: 100%">
            <el-table-column prop="formattedTime" label="时间" width="180" />
            <el-table-column prop="level" label="级别" width="80">
              <template #default="{ row }">
                <el-tag :type="getLogLevelType(row.level)" size="small">{{ row.level.toUpperCase() }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="module" label="模块" width="120" />
            <el-table-column prop="message" label="消息" show-overflow-tooltip />
            <el-table-column label="操作" width="80">
              <template #default="{ row }">
                <el-button type="primary" link size="small" @click="showLogDetail(row)">
                  详情
                </el-button>
              </template>
            </el-table-column>
          </el-table>

          <div class="log-stats">
            <span>总计: {{ logs.length }} 条</span>
            <span>错误: {{ getLogCount('error') }} 条</span>
            <span>警告: {{ getLogCount('warn') }} 条</span>
          </div>
        </div>
      </el-tab-pane>

      <!-- 关于 -->
      <el-tab-pane label="关于" name="about">
        <div class="card">
          <h3>课程目标达成度计算系统</h3>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="版本">v1.0.0</el-descriptions-item>
            <el-descriptions-item label="技术栈">Vue 3 + Django 5.x + MySQL 8.0</el-descriptions-item>
            <el-descriptions-item label="更新日期">2026-05-10</el-descriptions-item>
          </el-descriptions>
        </div>
      </el-tab-pane>
    </el-tabs>

    <!-- 日志详情对话框 -->
    <el-dialog v-model="showLogDetailDialog" title="日志详情" width="800px">
      <el-descriptions v-if="currentLog" :column="1" border>
        <el-descriptions-item label="时间">{{ currentLog.formattedTime }}</el-descriptions-item>
        <el-descriptions-item label="级别">
          <el-tag :type="getLogLevelType(currentLog.level)">{{ currentLog.level.toUpperCase() }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="模块">{{ currentLog.module }}</el-descriptions-item>
        <el-descriptions-item label="消息">{{ currentLog.message }}</el-descriptions-item>
        <el-descriptions-item label="数据" v-if="currentLog.data">
          <pre>{{ JSON.stringify(currentLog.data, null, 2) }}</pre>
        </el-descriptions-item>
        <el-descriptions-item label="错误" v-if="currentLog.error">
          <pre>{{ currentLog.error.stack || currentLog.error.message }}</pre>
        </el-descriptions-item>
        <el-descriptions-item label="URL">{{ currentLog.url }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'
import { changePassword } from '@/api/auth'
import logger, { loggerConfig } from '@/utils/logger'

const userStore = useUserStore()

const activeTab = ref('profile')
const passwordLoading = ref(false)

// 密码表单
const passwordFormRef = ref()
const passwordForm = reactive({
  old_password: '',
  new_password: '',
  new_password_confirm: ''
})

const validatePasswordConfirm = (rule, value, callback) => {
  if (value !== passwordForm.new_password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const passwordRules = {
  old_password: [
    { required: true, message: '请输入旧密码', trigger: 'blur' }
  ],
  new_password: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于 6 位', trigger: 'blur' }
  ],
  new_password_confirm: [
    { required: true, message: '请再次输入新密码', trigger: 'blur' },
    { validator: validatePasswordConfirm, trigger: 'blur' }
  ]
}

// 日志相关
const logs = ref([])
const logFilter = reactive({
  level: '',
  module: ''
})
const showLogDetailDialog = ref(false)
const currentLog = ref(null)

// 过滤后的日志
const filteredLogs = computed(() => {
  return logs.value.filter(log => {
    if (logFilter.level && log.level !== logFilter.level) return false
    if (logFilter.module && !log.module.includes(logFilter.module)) return false
    return true
  })
})

// 获取日志级别类型
const getLogLevelType = (level) => {
  const types = {
    error: 'danger',
    warn: 'warning',
    info: 'info',
    debug: ''
  }
  return types[level] || ''
}

// 获取日志数量
const getLogCount = (level) => {
  return logs.value.filter(log => log.level === level).length
}

// 刷新日志
const refreshLogs = () => {
  logs.value = logger.getLogs()
  ElMessage.success('日志已刷新')
}

// 导出日志
const exportLogs = () => {
  logger.exportLogs()
  ElMessage.success('日志已导出')
}

// 清空日志
const clearLogs = () => {
  logger.clearLogs()
  logs.value = []
  ElMessage.success('日志已清空')
}

// 显示日志详情
const showLogDetail = (log) => {
  currentLog.value = log
  showLogDetailDialog.value = true
}

// 修改密码
const handleChangePassword = async () => {
  await passwordFormRef.value.validate(async (valid) => {
    if (valid) {
      passwordLoading.value = true
      try {
        await changePassword(passwordForm)
        ElMessage.success('密码修改成功，请重新登录')
        activeTab.value = 'profile'
        // 清空表单
        Object.assign(passwordForm, {
          old_password: '',
          new_password: '',
          new_password_confirm: ''
        })
      } catch (error) {
        console.error('修改密码失败:', error)
      } finally {
        passwordLoading.value = false
      }
    }
  })
}

onMounted(() => {
  refreshLogs()
})
</script>

<style scoped lang="scss">
.system-settings {
  .log-controls {
    margin-bottom: 20px;
    display: flex;
    gap: 10px;
  }

  .log-stats {
    margin-top: 20px;
    padding-top: 20px;
    border-top: 1px solid #EBEEF5;
    display: flex;
    gap: 20px;
    color: #606266;
    font-size: 14px;
  }

  pre {
    background: #f5f7fa;
    padding: 10px;
    border-radius: 4px;
    max-height: 300px;
    overflow: auto;
    font-size: 12px;
  }
}
</style>
