<template>
  <div class="class-detail">
    <div class="page-header">
      <el-button :icon="ArrowLeft" @click="$router.back()">返回</el-button>
      <h2 class="page-title">{{ classInfo?.class_name }} - 班级详情</h2>
    </div>

    <!-- 班级基本信息 -->
    <div class="card" v-loading="loading">
      <el-descriptions title="班级信息" :column="2" border>
        <el-descriptions-item label="班级名称">{{ classInfo?.class_name }}</el-descriptions-item>
        <el-descriptions-item label="所属课程">{{ classInfo?.course_name }}</el-descriptions-item>
        <el-descriptions-item label="授课教师">{{ classInfo?.teacher_name }}</el-descriptions-item>
        <el-descriptions-item label="学生人数">{{ classInfo?.student_count }}</el-descriptions-item>
      </el-descriptions>
    </div>

    <!-- 操作按钮 -->
    <div class="card">
      <div class="action-buttons">
        <el-button type="primary" :icon="Upload" @click="$router.push('/score-upload')">
          上传成绩
        </el-button>
        <el-button type="success" :icon="DataAnalysis" @click="$router.push('/achievement')">
          计算达成度
        </el-button>
        <el-button type="warning" :icon="Document" @click="$router.push('/reports')">
          生成报表
        </el-button>
      </div>
    </div>

    <!-- 课程目标配置 -->
    <div class="card">
      <h3 class="card-title">课程目标配置</h3>
      <el-table :data="objectives" style="width: 100%">
        <el-table-column prop="objective_code" label="目标编号" width="100" />
        <el-table-column prop="objective_name" label="目标名称" />
        <el-table-column prop="weight" label="权重%" width="100" />
        <el-table-column prop="item_count" label="考核项数" width="100" />
        <el-table-column label="总权重" width="100">
          <template #default="{ row }">
            {{ row.total_weight }}%
            <span v-if="row.total_weight !== row.weight" style="color: #F56C6C; margin-left: 10px;">
              (应为 {{ row.weight }}%)
            </span>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 学生列表 -->
    <div class="card">
      <div class="card-header">
        <h3 class="card-title">学生列表</h3>
        <el-button type="primary" :icon="Plus" @click="showAddStudentDialog = true">
          添加学生
        </el-button>
      </div>
      <el-input
        v-model="searchKeyword"
        placeholder="搜索学号或姓名"
        style="width: 300px; margin-bottom: 15px;"
        clearable
      >
        <template #prefix>
          <el-icon><Search /></el-icon>
        </template>
      </el-input>
      <el-table :data="filteredStudents" style="width: 100%">
        <el-table-column prop="student_no" label="学号" width="120" />
        <el-table-column prop="student_name" label="姓名" width="120" />
        <el-table-column prop="gender" label="性别" width="80" />
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleEditStudent(row)">
              编辑
            </el-button>
            <el-button type="danger" link size="small" @click="handleDeleteStudent(row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      <div style="margin-top: 15px; text-align: center;">
        <span style="color: #909399;">共 {{ filteredStudents.length }} 名学生</span>
      </div>
    </div>

    <!-- 添加学生对话框 -->
    <el-dialog v-model="showAddStudentDialog" :title="editMode ? '编辑学生' : '添加学生'" width="500px">
      <el-form ref="studentFormRef" :model="studentForm" :rules="studentRules" label-width="100px">
        <el-form-item label="学号" prop="student_no">
          <el-input v-model="studentForm.student_no" placeholder="请输入学号" />
        </el-form-item>
        <el-form-item label="姓名" prop="student_name">
          <el-input v-model="studentForm.student_name" placeholder="请输入姓名" />
        </el-form-item>
        <el-form-item label="性别" prop="gender">
          <el-radio-group v-model="studentForm.gender">
            <el-radio label="男">男</el-radio>
            <el-radio label="女">女</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddStudentDialog = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmitStudent">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft, Search, Plus, Upload, DataAnalysis, Document } from '@element-plus/icons-vue'
import { getClass, getCourse, createStudent, updateStudent, deleteStudent } from '@/api/course'

const route = useRoute()
const classId = route.params.id

const loading = ref(false)
const classInfo = ref(null)
const objectives = ref([])
const students = ref([])
const searchKeyword = ref('')
const showAddStudentDialog = ref(false)
const editMode = ref(false)
const submitting = ref(false)
const studentFormRef = ref()

const studentForm = reactive({
  id: null,
  student_no: '',
  student_name: '',
  gender: ''
})

const studentRules = {
  student_no: [{ required: true, message: '请输入学号', trigger: 'blur' }],
  student_name: [{ required: true, message: '请输入姓名', trigger: 'blur' }]
}

// 过滤后的学生列表
const filteredStudents = computed(() => {
  if (!searchKeyword.value) {
    return students.value
  }
  const keyword = searchKeyword.value.toLowerCase()
  return students.value.filter(
    student =>
      student.student_no.toLowerCase().includes(keyword) ||
      student.student_name.toLowerCase().includes(keyword)
  )
})

// 加载班级详情
const loadClassDetail = async () => {
  loading.value = true
  try {
    const res = await getClass(classId)
    classInfo.value = res.data
    objectives.value = res.data.objectives || []
    students.value = res.data.students || []
  } catch (error) {
    console.error('加载班级详情失败:', error)
    ElMessage.error('加载失败')
  } finally {
    loading.value = false
  }
}

// 编辑学生
const handleEditStudent = (student) => {
  editMode.value = true
  Object.assign(studentForm, {
    id: student.id,
    student_no: student.student_no,
    student_name: student.student_name,
    gender: student.gender
  })
  showAddStudentDialog.value = true
}

// 删除学生
const handleDeleteStudent = (student) => {
  ElMessageBox.confirm(
    `确定要删除学生"${student.student_name}"吗？`,
    '提示',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(async () => {
    try {
      await deleteStudent(student.id)
      ElMessage.success('删除成功')
      loadClassDetail()
    } catch (error) {
      console.error('删除失败:', error)
      ElMessage.error('删除失败')
    }
  }).catch(() => {})
}

// 提交学生表单
const handleSubmitStudent = () => {
  studentFormRef.value.validate(async (valid) => {
    if (valid) {
      submitting.value = true
      try {
        const data = {
          student_no: studentForm.student_no,
          student_name: studentForm.student_name,
          gender: studentForm.gender,
          class_obj: classId
        }

        if (editMode.value) {
          await updateStudent(studentForm.id, data)
          ElMessage.success('更新成功')
        } else {
          await createStudent(data)
          ElMessage.success('添加成功')
        }

        showAddStudentDialog.value = false
        // 重置表单
        Object.assign(studentForm, {
          id: null,
          student_no: '',
          student_name: '',
          gender: ''
        })
        loadClassDetail()
      } catch (error) {
        console.error('提交失败:', error)
        ElMessage.error('操作失败')
      } finally {
        submitting.value = false
      }
    }
  })
}

onMounted(() => {
  loadClassDetail()
})
</script>

<style scoped lang="scss">
.class-detail {
  .action-buttons {
    display: flex;
    gap: 10px;
  }

  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .card-title {
    font-size: 16px;
    font-weight: 600;
    color: #303133;
    margin: 0 0 20px 0;
  }
}
</style>
