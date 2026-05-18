<template>
  <div class="course-detail" v-loading="loading">
    <div class="page-header">
      <el-button :icon="ArrowLeft" @click="$router.back()">返回</el-button>
      <h2 class="page-title">{{ course?.course_name }} - 课程详情</h2>
    </div>

    <!-- 课程基本信息 -->
    <div class="card" v-if="course">
      <h3 class="card-title">基本信息</h3>
      <el-descriptions :column="2" border>
        <el-descriptions-item label="课程代码">{{ course.course_code }}</el-descriptions-item>
        <el-descriptions-item label="学期">{{ course.semester }}</el-descriptions-item>
        <el-descriptions-item label="授课教师">{{ course.teacher_name }}</el-descriptions-item>
        <el-descriptions-item label="课程目标数">{{ course.objective_count }}</el-descriptions-item>
        <el-descriptions-item label="权重总和" :span="2">
          <span :class="{ 'text-danger': course.total_weight !== 100 }">
            {{ course.total_weight }}%
          </span>
        </el-descriptions-item>
        <el-descriptions-item label="课程描述" :span="2">
          {{ course.description || '-' }}
        </el-descriptions-item>
      </el-descriptions>
    </div>

    <!-- 班级列表 -->
    <div class="card">
      <div class="card-header">
        <h3 class="card-title">班级列表</h3>
        <el-button type="primary" :icon="Plus" @click="showClassDialog = true">
          添加班级
        </el-button>
      </div>
      <el-table :data="course?.classes || []" style="width: 100%">
        <el-table-column prop="class_name" label="班级名称" />
        <el-table-column prop="student_count" label="学生人数" width="100" />
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="$router.push(`/classes/${row.id}`)">
              查看详情
            </el-button>
            <el-button type="danger" link size="small" @click="handleDeleteClass(row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 课程目标 -->
    <div class="card">
      <div class="card-header">
        <h3 class="card-title">课程目标配置</h3>
        <el-button type="primary" :icon="Plus" @click="handleAddObjective">
          添加课程目标
        </el-button>
      </div>

      <div class="objectives-wrapper">
        <div
          v-for="(objective, index) in objectives"
          :key="objective.id"
          class="objective-item"
        >
          <div class="objective-header">
            <span class="objective-title">
              目标 {{ index + 1 }}: {{ objective.objective_name }}
              <el-tag size="small" type="info">{{ objective.weight }}%</el-tag>
            </span>
            <div class="objective-actions">
              <el-button type="primary" link size="small" @click="handleEditObjective(objective)">
                编辑
              </el-button>
              <el-button type="danger" link size="small" @click="handleDeleteObjective(objective)">
                删除
              </el-button>
            </div>
          </div>

          <!-- 考核项 -->
          <div class="items-wrapper">
            <div class="item-header">
              <span>考核项</span>
              <el-button type="primary" link size="small" @click="handleAddItem(objective)">
                添加考核项
              </el-button>
            </div>
            <el-table :data="objective.assessment_items" size="small" style="width: 100%">
              <el-table-column prop="item_name" label="考核项名称" />
              <el-table-column prop="weight" label="权重%" width="100" />
              <el-table-column prop="max_score" label="满分值" width="100" />
              <el-table-column prop="score_type_display" label="成绩类型" width="100" />
              <el-table-column label="操作" width="120">
                <template #default="{ row }">
                  <el-button type="primary" link size="small" @click="handleEditItem(row, objective)">
                    编辑
                  </el-button>
                  <el-button type="danger" link size="small" @click="handleDeleteItem(row)">
                    删除
                  </el-button>
                </template>
              </el-table-column>
            </el-table>
            <div class="item-total">
              考核项权重总和: {{ getItemTotalWeight(objective) }}%
              <span :class="{ 'text-danger': getItemTotalWeight(objective) !== objective.weight }">
                (应为 {{ objective.weight }}%)
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 添加班级对话框 -->
    <el-dialog v-model="showClassDialog" title="添加班级" width="500px">
      <el-form :model="classForm" :rules="classRules" ref="classFormRef" label-width="100px">
        <el-form-item label="班级名称" prop="class_name">
          <el-input v-model="classForm.class_name" placeholder="请输入班级名称" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showClassDialog = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleAddClass">确定</el-button>
      </template>
    </el-dialog>

    <!-- 课程目标对话框 -->
    <el-dialog v-model="showObjectiveDialog" :title="editMode ? '编辑课程目标' : '添加课程目标'" width="600px">
      <el-form :model="objectiveForm" :rules="objectiveRules" ref="objectiveFormRef" label-width="100px">
        <el-form-item label="目标编号" prop="objective_code">
          <el-input v-model="objectiveForm.objective_code" placeholder="自动生成" disabled />
        </el-form-item>
        <el-form-item label="目标名称" prop="objective_name">
          <el-input v-model="objectiveForm.objective_name" placeholder="请输入目标名称" />
        </el-form-item>
        <el-form-item label="权重%" prop="weight">
          <el-input-number v-model="objectiveForm.weight" :min="0" :max="100" :precision="2" />
          <span class="weight-tip">当前课程目标权重总和: {{ totalWeight }}%</span>
        </el-form-item>
        <el-form-item label="目标描述">
          <el-input v-model="objectiveForm.description" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showObjectiveDialog = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmitObjective">确定</el-button>
      </template>
    </el-dialog>

    <!-- 考核项对话框 -->
    <el-dialog v-model="showItemDialog" :title="editMode ? '编辑考核项' : '添加考核项'" width="600px">
      <el-form :model="itemForm" :rules="itemRules" ref="itemFormRef" label-width="100px">
        <el-form-item label="考核项名称" prop="item_name">
          <el-input v-model="itemForm.item_name" placeholder="请输入考核项名称" />
        </el-form-item>
        <el-form-item label="权重%" prop="weight">
          <el-input-number v-model="itemForm.weight" :min="0" :max="100" :precision="2" />
          <span class="weight-tip">所属课程目标权重: {{ currentObjective?.weight }}%</span>
        </el-form-item>
        <el-form-item label="满分值" prop="max_score">
          <el-input-number v-model="itemForm.max_score" :min="1" :precision="2" />
        </el-form-item>
        <el-form-item label="成绩类型" prop="score_type">
          <el-select v-model="itemForm.score_type">
            <el-option label="百分制" value="percentage" />
            <el-option label="五分制" value="five_level" />
            <el-option label="等级制" value="grade" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showItemDialog = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmitItem">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft, Plus } from '@element-plus/icons-vue'
import {
  getCourse, createClass, deleteClass,
  getObjectives, createObjective, updateObjective, deleteObjective,
  createAssessmentItem, updateAssessmentItem, deleteAssessmentItem
} from '@/api/course'

const route = useRoute()
const courseId = route.params.id

const loading = ref(false)
const submitLoading = ref(false)
const editMode = ref(false)

// 课程信息
const course = ref(null)
const objectives = ref([])
const currentObjective = ref(null)

// 对话框
const showClassDialog = ref(false)
const showObjectiveDialog = ref(false)
const showItemDialog = ref(false)

// 表单引用
const classFormRef = ref()
const objectiveFormRef = ref()
const itemFormRef = ref()

// 班级表单
const classForm = reactive({ class_name: '' })
const classRules = {
  class_name: [{ required: true, message: '请输入班级名称', trigger: 'blur' }]
}

// 课程目标表单
const objectiveForm = reactive({
  id: null,
  objective_code: '',
  objective_name: '',
  weight: 0,
  description: ''
})
const objectiveRules = {
  objective_name: [{ required: true, message: '请输入目标名称', trigger: 'blur' }],
  weight: [{ required: true, message: '请输入权重', trigger: 'blur' }]
}

// 考核项表单
const itemForm = reactive({
  id: null,
  item_name: '',
  weight: 0,
  max_score: 100,
  score_type: 'percentage'
})
const itemRules = {
  item_name: [{ required: true, message: '请输入考核项名称', trigger: 'blur' }],
  weight: [{ required: true, message: '请输入权重', trigger: 'blur' }]
}

// 计算总权重
const totalWeight = computed(() => {
  return objectives.value.reduce((sum, obj) => sum + (obj.weight || 0), 0)
})

// 获取考核项权重总和
const getItemTotalWeight = (objective) => {
  return objective.assessment_items?.reduce((sum, item) => sum + (item.weight || 0), 0) || 0
}

// 加载课程详情
const loadCourseDetail = async () => {
  loading.value = true
  try {
    const res = await getCourse(courseId)
    course.value = res.data
    objectives.value = res.data.objectives || []
  } catch (error) {
    console.error('加载课程详情失败:', error)
  } finally {
    loading.value = false
  }
}

// 添加班级
const handleAddClass = async () => {
  await classFormRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        await createClass({ class_name: classForm.class_name, course: courseId })
        ElMessage.success('添加成功')
        showClassDialog.value = false
        classForm.class_name = ''
        loadCourseDetail()
      } catch (error) {
        console.error('添加班级失败:', error)
      } finally {
        submitLoading.value = false
      }
    }
  })
}

// 删除班级
const handleDeleteClass = (row) => {
  ElMessageBox.confirm(`确定要删除班级"${row.class_name}"吗？`, '提示', {
    type: 'warning'
  }).then(async () => {
    try {
      await deleteClass(row.id)
      ElMessage.success('删除成功')
      loadCourseDetail()
    } catch (error) {
      console.error('删除失败:', error)
    }
  }).catch(() => {})
}

// 添加课程目标
const handleAddObjective = () => {
  editMode.value = false
  Object.assign(objectiveForm, {
    id: null,
    objective_code: `O${objectives.value.length + 1}`,
    objective_name: '',
    weight: 0,
    description: ''
  })
  showObjectiveDialog.value = true
}

// 编辑课程目标
const handleEditObjective = (row) => {
  editMode.value = true
  Object.assign(objectiveForm, {
    id: row.id,
    objective_code: row.objective_code,
    objective_name: row.objective_name,
    weight: row.weight,
    description: row.description || ''
  })
  showObjectiveDialog.value = true
}

// 提交课程目标
const handleSubmitObjective = () => {
  objectiveFormRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        const data = {
          course: courseId,
          objective_code: objectiveForm.objective_code,
          objective_name: objectiveForm.objective_name,
          weight: objectiveForm.weight,
          description: objectiveForm.description
        }

        if (editMode.value) {
          await updateObjective(objectiveForm.id, data)
        } else {
          await createObjective(data)
        }

        ElMessage.success(editMode.value ? '更新成功' : '添加成功')
        showObjectiveDialog.value = false
        loadCourseDetail()
      } catch (error) {
        console.error('操作失败:', error)
      } finally {
        submitLoading.value = false
      }
    }
  })
}

// 删除课程目标
const handleDeleteObjective = (row) => {
  ElMessageBox.confirm(`确定要删除课程目标"${row.objective_name}"吗？`, '提示', {
    type: 'warning'
  }).then(async () => {
    try {
      await deleteObjective(row.id)
      ElMessage.success('删除成功')
      loadCourseDetail()
    } catch (error) {
      console.error('删除失败:', error)
    }
  }).catch(() => {})
}

// 添加考核项
const handleAddItem = (objective) => {
  editMode.value = false
  currentObjective.value = objective
  Object.assign(itemForm, {
    id: null,
    item_name: '',
    weight: 0,
    max_score: 100,
    score_type: 'percentage'
  })
  showItemDialog.value = true
}

// 编辑考核项
const handleEditItem = (row, objective) => {
  editMode.value = true
  currentObjective.value = objective
  Object.assign(itemForm, {
    id: row.id,
    item_name: row.item_name,
    weight: row.weight,
    max_score: row.max_score,
    score_type: row.score_type
  })
  showItemDialog.value = true
}

// 提交考核项
const handleSubmitItem = () => {
  itemFormRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true
      try {
        const data = {
          objective: currentObjective.value.id,
          item_name: itemForm.item_name,
          weight: itemForm.weight,
          max_score: itemForm.max_score,
          score_type: itemForm.score_type
        }

        if (editMode.value) {
          await updateAssessmentItem(itemForm.id, data)
        } else {
          await createAssessmentItem(data)
        }

        ElMessage.success(editMode.value ? '更新成功' : '添加成功')
        showItemDialog.value = false
        loadCourseDetail()
      } catch (error) {
        console.error('操作失败:', error)
      } finally {
        submitLoading.value = false
      }
    }
  })
}

// 删除考核项
const handleDeleteItem = (row) => {
  ElMessageBox.confirm(`确定要删除考核项"${row.item_name}"吗？`, '提示', {
    type: 'warning'
  }).then(async () => {
    try {
      await deleteAssessmentItem(row.id)
      ElMessage.success('删除成功')
      loadCourseDetail()
    } catch (error) {
      console.error('删除失败:', error)
    }
  }).catch(() => {})
}

onMounted(() => {
  loadCourseDetail()
})
</script>

<style scoped lang="scss">
.course-detail {
  .weight-tip {
    margin-left: 10px;
    font-size: 12px;
    color: #909399;
  }

  .text-danger {
    color: #F56C6C;
    font-weight: 600;
  }

  .objectives-wrapper {
    display: flex;
    flex-direction: column;
    gap: 20px;
  }

  .objective-item {
    border: 1px solid #DCDFE6;
    border-radius: 4px;
    padding: 20px;
    background: #fafafa;

    .objective-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 15px;

      .objective-title {
        font-size: 16px;
        font-weight: 600;
        color: #303133;
      }
    }

    .items-wrapper {
      background: #fff;
      padding: 15px;
      border-radius: 4px;

      .item-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 10px;
        font-weight: 600;
      }

      .item-total {
        margin-top: 10px;
        text-align: right;
        font-size: 14px;
        color: #606266;
      }
    }
  }
}
</style>
