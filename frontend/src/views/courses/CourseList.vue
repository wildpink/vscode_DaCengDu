<template>
  <div class="course-list">
    <div class="page-header">
      <h2 class="page-title">课程管理</h2>
      <el-button type="primary" :icon="Plus" @click="showCreateDialog = true">
        新建课程
      </el-button>
    </div>

    <!-- 搜索栏 -->
    <div class="card search-bar">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="课程名称">
          <el-input v-model="searchForm.search" placeholder="请输入课程名称或代码" clearable />
        </el-form-item>
        <el-form-item label="学期">
          <el-select v-model="searchForm.semester" placeholder="请选择学期" clearable>
            <el-option label="2024-2025-1" value="2024-2025-1" />
            <el-option label="2024-2025-2" value="2024-2025-2" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :icon="Search" @click="loadCourses">搜索</el-button>
          <el-button :icon="Refresh" @click="resetSearch">重置</el-button>
        </el-form-item>
      </el-form>
    </div>

    <!-- 课程列表 -->
    <div class="card">
      <el-table :data="courses" v-loading="loading" style="width: 100%">
        <el-table-column prop="course_code" label="课程代码" width="120" />
        <el-table-column prop="course_name" label="课程名称" />
        <el-table-column prop="semester" label="学期" width="100" />
        <el-table-column prop="teacher_name" label="授课教师" width="100" />
        <el-table-column prop="class_count" label="班级数" width="80" />
        <el-table-column prop="objective_count" label="课程目标数" width="100" />
        <el-table-column prop="total_weight" label="权重总和" width="100">
          <template #default="{ row }">
            <span :class="{ 'text-danger': row.total_weight !== 100 }">
              {{ row.total_weight }}%
            </span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="$router.push(`/courses/${row.id}`)">
              查看详情
            </el-button>
            <el-button type="primary" link size="small" @click="handleEdit(row)">
              编辑
            </el-button>
            <el-button type="danger" link size="small" @click="handleDelete(row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          :total="pagination.total"
          @size-change="loadCourses"
          @current-change="loadCourses"
        />
      </div>
    </div>

    <!-- 创建/编辑课程对话框 -->
    <el-dialog
      v-model="showCreateDialog"
      :title="editMode ? '编辑课程' : '新建课程'"
      width="600px"
    >
      <el-form
        ref="courseFormRef"
        :model="courseForm"
        :rules="courseRules"
        label-width="100px"
      >
        <el-form-item label="课程代码" prop="course_code">
          <el-input v-model="courseForm.course_code" placeholder="请输入课程代码" />
        </el-form-item>
        <el-form-item label="课程名称" prop="course_name">
          <el-input v-model="courseForm.course_name" placeholder="请输入课程名称" />
        </el-form-item>
        <el-form-item label="学期" prop="semester">
          <el-select v-model="courseForm.semester" placeholder="请选择学期">
            <el-option label="2024-2025-1" value="2024-2025-1" />
            <el-option label="2024-2025-2" value="2024-2025-2" />
          </el-select>
        </el-form-item>
        <el-form-item label="课程描述" prop="description">
          <el-input
            v-model="courseForm.description"
            type="textarea"
            :rows="3"
            placeholder="请输入课程描述"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Search, Refresh } from '@element-plus/icons-vue'
import { getCourses, createCourse, updateCourse, deleteCourse } from '@/api/course'

const loading = ref(false)
const submitLoading = ref(false)
const showCreateDialog = ref(false)
const editMode = ref(false)
const courseFormRef = ref()

// 搜索表单
const searchForm = reactive({
  search: '',
  semester: ''
})

// 分页
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

// 课程列表
const courses = ref([])

// 课程表单
const courseForm = reactive({
  id: null,
  course_code: '',
  course_name: '',
  semester: '',
  description: ''
})

const courseRules = {
  course_code: [
    { required: true, message: '请输入课程代码', trigger: 'blur' }
  ],
  course_name: [
    { required: true, message: '请输入课程名称', trigger: 'blur' }
  ],
  semester: [
    { required: true, message: '请选择学期', trigger: 'change' }
  ]
}

// 加载课程列表
const loadCourses = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize,
      search: searchForm.search || undefined,
      semester: searchForm.semester || undefined
    }
    const res = await getCourses(params)
    courses.value = res.data.results || []
    pagination.total = res.data.count || 0
  } catch (error) {
    console.error('加载课程列表失败:', error)
  } finally {
    loading.value = false
  }
}

// 重置搜索
const resetSearch = () => {
  searchForm.search = ''
  searchForm.semester = ''
  pagination.page = 1
  loadCourses()
}

// 编辑课程
const handleEdit = (row) => {
  editMode.value = true
  Object.assign(courseForm, {
    id: row.id,
    course_code: row.course_code,
    course_name: row.course_name,
    semester: row.semester,
    description: row.description || ''
  })
  showCreateDialog.value = true
}

// 删除课程
const handleDelete = (row) => {
  ElMessageBox.confirm(
    `确定要删除课程"${row.course_name}"吗？删除后无法恢复。`,
    '提示',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(async () => {
    try {
      await deleteCourse(row.id)
      ElMessage.success('删除成功')
      loadCourses()
    } catch (error) {
      console.error('删除失败:', error)
    }
  }).catch(() => {})
}

// 提交表单
const handleSubmit = () => {
  courseFormRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        const data = {
          course_code: courseForm.course_code,
          course_name: courseForm.course_name,
          semester: courseForm.semester,
          description: courseForm.description
        }

        if (editMode.value) {
          await updateCourse(courseForm.id, data)
          ElMessage.success('更新成功')
        } else {
          await createCourse(data)
          ElMessage.success('创建成功')
        }

        showCreateDialog.value = false
        loadCourses()
      } catch (error) {
        console.error('提交失败:', error)
      } finally {
        submitLoading.value = false
      }
    }
  })
}

onMounted(() => {
  loadCourses()
})
</script>

<style scoped lang="scss">
.course-list {
  .search-bar {
    margin-bottom: 20px;
  }

  .pagination-wrapper {
    margin-top: 20px;
    display: flex;
    justify-content: flex-end;
  }

  .text-danger {
    color: #F56C6C;
    font-weight: 600;
  }
}
</style>
