<template>
  <div class="data-sharing">
    <div class="page-header">
      <h2 class="page-title">数据共享</h2>
    </div>

    <el-tabs v-model="activeTab">
      <!-- 我接收的共享 -->
      <el-tab-pane label="我接收的共享" name="received">
        <div class="card">
          <div class="table-wrapper">
            <el-table :data="sharedToMe" v-loading="loading" style="width: 100%">
              <el-table-column prop="class_name" label="班级名称" width="200" />
              <el-table-column prop="course_code" label="课程代码" width="120" />
              <el-table-column prop="course_name" label="课程名称" />
              <el-table-column prop="shared_by" label="共享者" width="120" />
              <el-table-column prop="shared_time" label="共享时间" width="180">
                <template #default="{ row }">
                  {{ formatDate(row.shared_time) }}
                </template>
              </el-table-column>
              <el-table-column prop="note" label="备注" min-width="150" />
              <el-table-column label="操作" width="120" fixed="right">
                <template #default="{ row }">
                  <el-button type="primary" link size="small" @click="handleViewData(row)">
                    查看数据
                  </el-button>
                </template>
              </el-table-column>
            </el-table>
          </div>
        </div>
      </el-tab-pane>

      <!-- 我发起的共享 -->
      <el-tab-pane label="我发起的共享" name="shared">
        <div class="card">
          <div style="margin-bottom: 20px;">
            <el-button type="primary" :icon="Plus" @click="showShareDialog = true">
              发起新共享
            </el-button>
          </div>
          <div class="table-wrapper">
            <el-table :data="sharedByMe" v-loading="loading" style="width: 100%">
              <el-table-column prop="class_name" label="班级名称" width="200" />
              <el-table-column prop="shared_to_name" label="共享给" width="120" />
              <el-table-column prop="note" label="备注" min-width="200" />
              <el-table-column prop="status_display" label="状态" width="100">
                <template #default="{ row }">
                  <el-tag :type="row.status === 'active' ? 'success' : 'info'" size="small">
                    {{ row.status_display }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="shared_time" label="共享时间" width="180">
                <template #default="{ row }">
                  {{ formatDate(row.shared_time) }}
                </template>
              </el-table-column>
              <el-table-column label="操作" width="150" fixed="right">
                <template #default="{ row }">
                  <el-button
                    v-if="row.status === 'active'"
                    type="danger"
                    link
                    size="small"
                    @click="handleRevoke(row)"
                  >
                    撤销
                  </el-button>
                  <span v-else style="color: #909399;">已撤销</span>
                </template>
              </el-table-column>
            </el-table>
          </div>
        </div>
      </el-tab-pane>
    </el-tabs>

    <!-- 发起共享对话框 -->
    <el-dialog v-model="showShareDialog" title="发起新数据共享" width="500px">
      <el-form ref="shareFormRef" :model="shareForm" :rules="shareRules" label-width="100px">
        <el-form-item label="选择班级" prop="class_obj">
          <el-select v-model="shareForm.class_obj" placeholder="请选择班级" style="width: 100%">
            <el-option
              v-for="cls in myClasses"
              :key="cls.id"
              :label="`${cls.class_name} (${cls.course_name})`"
              :value="cls.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="共享给" prop="shared_to">
          <el-select
            v-model="shareForm.shared_to"
            placeholder="请选择用户"
            filterable
            remote
            :remote-method="searchUsers"
            :loading="searchingUsers"
            style="width: 100%"
          >
            <el-option
              v-for="user in teacherUsers"
              :key="user.id"
              :label="user.real_name || user.username"
              :value="user.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="备注">
          <el-input
            v-model="shareForm.note"
            type="textarea"
            :rows="3"
            placeholder="请输入备注信息（可选）"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showShareDialog = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleCreateShare">
          发起共享
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { getMySharedClasses, getDataSharings, createDataSharing, revokeDataSharing } from '@/api/report'
import { getClasses } from '@/api/course'
import { getUsers } from '@/api/auth'
import { formatDate } from '@/utils'

const activeTab = ref('received')
const loading = ref(false)
const showShareDialog = ref(false)
const submitting = ref(false)
const shareFormRef = ref()
const searchingUsers = ref(false)

const sharedToMe = ref([])
const sharedByMe = ref([])
const myClasses = ref([])
const teacherUsers = ref([])

const shareForm = reactive({
  class_obj: null,
  shared_to: null,
  note: ''
})

const shareRules = {
  class_obj: [{ required: true, message: '请选择班级', trigger: 'change' }],
  shared_to: [{ required: true, message: '请选择共享给的用户', trigger: 'change' }]
}

// 加载共享数据
const loadSharedData = async () => {
  loading.value = true
  try {
    // 加载我接收的共享
    const res = await getMySharedClasses()
    sharedToMe.value = res.data || []

    // 加载我发起的共享
    const sharingsRes = await getDataSharings()
    sharedByMe.value = sharingsRes.data.results || []
  } catch (error) {
    console.error('加载共享数据失败:', error)
  } finally {
    loading.value = false
  }
}

// 加载我的班级列表
const loadMyClasses = async () => {
  try {
    const res = await getClasses()
    myClasses.value = res.data.results || []
  } catch (error) {
    console.error('加载班级列表失败:', error)
  }
}

// 搜索用户
const searchUsers = async (query) => {
  if (!query) {
    teacherUsers.value = []
    return
  }
  searchingUsers.value = true
  try {
    const res = await getUsers({ search: query })
    teacherUsers.value = res.data.results || []
  } catch (error) {
    console.error('搜索用户失败:', error)
  } finally {
    searchingUsers.value = false
  }
}

// 创建共享
const handleCreateShare = async () => {
  await shareFormRef.value.validate(async (valid) => {
    if (valid) {
      submitting.value = true
      try {
        await createDataSharing(shareForm)
        ElMessage.success('共享成功')
        showShareDialog.value = false
        // 重置表单
        Object.assign(shareForm, {
          class_obj: null,
          shared_to: null,
          note: ''
        })
        loadSharedData()
      } catch (error) {
        console.error('创建共享失败:', error)
        ElMessage.error('创建共享失败')
      } finally {
        submitting.value = false
      }
    }
  })
}

// 撤销共享
const handleRevoke = async (row) => {
  try {
    await revokeDataSharing(row.id)
    ElMessage.success('已撤销共享')
    loadSharedData()
  } catch (error) {
    console.error('撤销共享失败:', error)
    ElMessage.error('撤销共享失败')
  }
}

// 查看数据
const handleViewData = (row) => {
  ElMessage.info(`查看班级 ${row.class_name} 的数据`)
  // TODO: 跳转到课程详情或成绩导入页面
}

onMounted(() => {
  loadSharedData()
  loadMyClasses()
})
</script>

<style scoped lang="scss">
.data-sharing {
  .table-wrapper {
    background: #fff;
    border-radius: 4px;
    padding: 20px;
  }
}
</style>
