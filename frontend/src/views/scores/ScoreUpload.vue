<template>
  <div class="score-upload">
    <div class="page-header">
      <h2 class="page-title">成绩导入</h2>
    </div>

    <!-- 选择班级 -->
    <div class="card">
      <h3 class="card-title">1. 选择班级</h3>
      <el-select v-model="selectedClassId" placeholder="请选择班级" @change="handleClassChange" style="width: 300px">
        <el-option
          v-for="cls in classes"
          :key="cls.id"
          :label="cls.class_name"
          :value="cls.id"
        >
          <span>{{ cls.class_name }}</span>
          <span style="color: #8492a6; font-size: 12px">({{ cls.course_name }})</span>
        </el-option>
      </el-select>
    </div>

    <!-- 上传文件 -->
    <div class="card" v-if="selectedClassId">
      <h3 class="card-title">2. 上传成绩文件</h3>
      <el-upload
        ref="uploadRef"
        :action="uploadUrl"
        :headers="uploadHeaders"
        :data="{ class_id: selectedClassId }"
        :on-success="handleUploadSuccess"
        :on-error="handleUploadError"
        :before-upload="beforeUpload"
        :show-file-list="true"
        :limit="1"
        accept=".xlsx,.xls"
        drag
      >
        <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
        <div class="el-upload__text">
          将 Excel 文件拖到此处，或<em>点击上传</em>
        </div>
        <template #tip>
          <div class="el-upload__tip">
            只支持 .xlsx/.xls 格式，文件大小不超过 10MB
          </div>
        </template>
      </el-upload>
    </div>

    <!-- 数据预览和配置 -->
    <div class="card" v-if="uploadRecord">
      <h3 class="card-title">3. 数据预览和配置</h3>

      <!-- 数据预览 -->
      <div v-if="previewData">
        <el-table :data="previewData.rows.slice(0, 10)" border style="width: 100%; margin-bottom: 20px">
          <el-table-column
            v-for="(header, index) in previewData.headers"
            :key="index"
            :prop="'col' + index"
            :label="header"
            min-width="120"
          >
            <template #default="{ row }">
              {{ row['col' + index] }}
            </template>
          </el-table-column>
        </el-table>
        <div style="text-align: center; color: #909399; font-size: 12px">
          共 {{ previewData.total_rows }} 行数据，预览前 10 行
        </div>
      </div>

      <!-- 列映射配置 -->
      <div v-if="previewData">
        <h4>配置列映射</h4>
        <el-form :model="columnMapping" label-width="120px">
          <el-form-item label="学号列">
            <el-select v-model="columnMapping.student_no_column" placeholder="选择学号列">
              <el-option
                v-for="(header, index) in previewData.headers"
                :key="index"
                :label="header"
                :value="index"
              />
            </el-select>
          </el-form-item>
          <el-form-item label="姓名列">
            <el-select v-model="columnMapping.student_name_column" placeholder="选择姓名列">
              <el-option
                v-for="(header, index) in previewData.headers"
                :key="index"
                :label="header"
                :value="index"
              />
            </el-select>
          </el-form-item>
        </el-form>

        <!-- 考核项映射 -->
        <h4>考核项数据映射</h4>
        <el-table :data="assessmentItems" border style="width: 100%">
          <el-table-column prop="item_name" label="考核项名称" />
          <el-table-column prop="weight" label="权重%" />
          <el-table-column prop="score_type_display" label="成绩类型" />
          <el-table-column label="对应列" width="200">
            <template #default="{ row }">
              <el-select v-model="columnMapping.item_mappings[row.id]" placeholder="选择列" clearable>
                <el-option
                  v-for="(header, index) in previewData.headers"
                  :key="index"
                  :label="header"
                  :value="index"
                />
              </el-select>
            </template>
          </el-table-column>
        </el-table>

        <div style="margin-top: 20px; text-align: center">
          <el-button type="primary" :loading="importing" @click="handleImport">
            开始导入
          </el-button>
        </div>
      </div>
    </div>

    <!-- 导入结果 -->
    <div class="card" v-if="importResult">
      <h3 class="card-title">4. 导入结果</h3>
      <el-alert
        :title="`成功导入 ${importResult.success_count} 条数据`"
        type="success"
        :closable="false"
        style="margin-bottom: 20px"
      />
      <el-alert
        v-if="importResult.error_count > 0"
        :title="`${importResult.error_count} 条数据导入失败`"
        type="error"
        :closable="false"
      />
      <div v-if="importResult.errors && importResult.errors.length > 0">
        <h4>错误详情</h4>
        <el-table :data="importResult.errors" border style="width: 100%">
          <el-table-column prop="row" label="行号" width="80" />
          <el-table-column prop="student_no" label="学号" width="120" />
          <el-table-column prop="error" label="错误信息" />
        </el-table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'
import { getClasses } from '@/api/course'
import { uploadScoreFile, previewUploadFile, importScoreData } from '@/api/score'
import { getAssessmentItems } from '@/api/course'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()

const selectedClassId = ref(null)
const classes = ref([])
const uploadRecord = ref(null)
const previewData = ref(null)
const assessmentItems = ref([])
const importing = ref(false)
const importResult = ref(null)
const uploadRef = ref()

const columnMapping = reactive({
  student_no_column: null,
  student_name_column: null,
  item_mappings: {}
})

const uploadUrl = ref('/api/scores/uploads/upload/')
const uploadHeaders = {
  'Authorization': `Bearer ${userStore.token}`
}

// 加载班级列表
const loadClasses = async () => {
  try {
    const res = await getClasses({ course__teacher: userStore.userInfo?.id })
    classes.value = res.data.results || []
  } catch (error) {
    console.error('加载班级列表失败:', error)
  }
}

// 处理班级选择
const handleClassChange = async () => {
  if (!selectedClassId.value) {
    uploadRecord.value = null
    previewData.value = null
    assessmentItems.value = []
    return
  }

  // 加载考核项列表
  await loadAssessmentItems()
}

// 加载考核项
const loadAssessmentItems = async () => {
  try {
    const res = await getAssessmentItems({ objective__course__class: selectedClassId.value })
    assessmentItems.value = res.data.results || []
  } catch (error) {
    console.error('加载考核项失败:', error)
  }
}

// 上传前验证
const beforeUpload = (file) => {
  const isExcel = file.name.endsWith('.xlsx') || file.name.endsWith('.xls')
  const isLt10M = file.size / 1024 / 1024 < 10

  if (!isExcel) {
    ElMessage.error('只能上传 Excel 文件!')
    return false
  }
  if (!isLt10M) {
    ElMessage.error('文件大小不能超过 10MB!')
    return false
  }
  return true
}

// 上传成功处理
const handleUploadSuccess = async (response) => {
  ElMessage.success('文件上传成功')
  uploadRecord.value = response.data

  // 预览文件
  await loadPreview()
}

// 上传失败处理
const handleUploadError = (error) => {
  ElMessage.error('文件上传失败')
  console.error('上传错误:', error)
}

// 加载预览
const loadPreview = async () => {
  try {
    const res = await previewUploadFile(uploadRecord.value.id)
    previewData.value = res.data
  } catch (error) {
    console.error('加载预览失败:', error)
  }
}

// 导入数据
const handleImport = async () => {
  // 验证配置
  if (columnMapping.student_no_column === null) {
    ElMessage.warning('请选择学号列')
    return
  }
  if (columnMapping.student_name_column === null) {
    ElMessage.warning('请选择姓名列')
    return
  }

  importing.value = true
  try {
    const res = await importScoreData(uploadRecord.value.id, {
      column_mapping: columnMapping,
      score_data: generateScoreData()
    })

    importResult.value = res.data
    ElMessage.success('导入完成')
  } catch (error) {
    console.error('导入失败:', error)
    ElMessage.error('导入失败')
  } finally {
    importing.value = false
  }
}

// 生成成绩数据（模拟）
const generateScoreData = () => {
  if (!previewData.value) return []

  const data = []
  for (let i = 1; i < previewData.value.total_rows; i++) {
    data.push({
      row: i,
      student_no: previewData.value.rows[i][columnMapping.student_no_column],
      student_name: previewData.value.rows[i][columnMapping.student_name_column],
      scores: columnMapping.item_mappings
    })
  }
  return data
}

onMounted(() => {
  loadClasses()
})
</script>

<style scoped lang="scss">
.score-upload {
  .card-title {
    font-size: 16px;
    font-weight: 600;
    color: #303133;
    margin: 0 0 20px 0;
  }

  .card {
    margin-bottom: 20px;

    h4 {
      font-size: 14px;
      font-weight: 600;
      color: #606266;
      margin: 20px 0 10px 0;
    }
  }

  :deep(.el-upload-dragger) {
    padding: 40px;
  }

  :deep(.el-icon--upload) {
    font-size: 67px;
    color: #409EFF;
  }
}
</style>
