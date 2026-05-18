<template>
  <div class="report-list">
    <div class="page-header">
      <h2 class="page-title">报表中心</h2>
      <el-button type="primary" :icon="Plus" @click="showGenerateDialog = true">
        生成报表
      </el-button>
    </div>

    <!-- 筛选条件 -->
    <div class="card search-bar">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="报表类型">
          <el-select v-model="searchForm.report_type" placeholder="全部" clearable @change="loadReports">
            <el-option label="全部" value="" />
            <el-option label="原始考核成绩表" value="raw_scores" />
            <el-option label="达成度分析表" value="achievement" />
            <el-option label="达成度分析图" value="chart" />
            <el-option label="合并达成度表" value="merged_achievement" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :icon="Search" @click="loadReports">搜索</el-button>
        </el-form-item>
      </el-form>
    </div>

    <!-- 报表列表 -->
    <div class="card">
      <el-table :data="reports" v-loading="loading" style="width: 100%">
        <el-table-column prop="class_name" label="班级名称" width="150" />
        <el-table-column prop="report_type_display" label="报表类型" width="150" />
        <el-table-column prop="file_name" label="文件名" min-width="200" />
        <el-table-column prop="file_size" label="文件大小" width="100">
          <template #default="{ row }">
            {{ formatFileSize(row.file_size) }}
          </template>
        </el-table-column>
        <el-table-column prop="creator_name" label="生成者" width="100" />
        <el-table-column prop="create_time" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.create_time) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleDownload(row)">
              <el-icon><Download /></el-icon> 下载
            </el-button>
            <el-button type="primary" link size="small" @click="handlePreview(row)">
              <el-icon><View /></el-icon> 预览
            </el-button>
            <el-button type="danger" link size="small" @click="handleDelete(row)">
              <el-icon><Delete /></el-icon> 删除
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
          @size-change="loadReports"
          @current-change="loadReports"
        />
      </div>
    </div>

    <!-- 生成报表对话框 -->
    <el-dialog v-model="showGenerateDialog" title="生成报表" width="600px">
      <el-form ref="generateFormRef" :model="generateForm" :rules="generateRules" label-width="100px">
        <el-form-item label="报表类型" prop="report_type">
          <el-select v-model="generateForm.report_type" placeholder="请选择报表类型">
            <el-option label="原始考核成绩表" value="raw_scores" />
            <el-option label="达成度分析表" value="achievement" />
            <el-option label="达成度分析图" value="chart" />
          </el-select>
        </el-form-item>
        <el-form-item label="班级" prop="class_id" v-if="generateForm.report_type !== 'merged_achievement'">
          <el-select v-model="generateForm.class_id" placeholder="请选择班级" filterable>
            <el-option
              v-for="cls in classList"
              :key="cls.id"
              :label="cls.class_name"
              :value="cls.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="选择班级" prop="class_ids" v-if="generateForm.report_type === 'merged_achievement'">
          <el-select
            v-model="generateForm.class_ids"
            placeholder="请选择班级（可多选）"
            multiple
            filterable
          style="width: 100%"
          >
            <el-option
              v-for="cls in classList"
              :key="cls.id"
              :label="cls.class_name"
              :value="cls.id"
            />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showGenerateDialog = false">取消</el-button>
        <el-button type="primary" :loading="generating" @click="handleGenerate">
          生成报表
        </el-button>
      </template>
    </el-dialog>

    <!-- 预览对话框 -->
    <el-dialog v-model="showPreviewDialog" title="报表预览" width="80%" fullscreen>
      <div v-if="previewReport">
        <div v-if="previewReport.report_type === 'chart'" style="width: 100%; text-align: center;">
          <img :src="getPreviewUrl(previewReport)" alt="报表图表" style="max-width: 100%; max-height: 70vh;" />
        </div>
        <div v-else>
          <el-alert title="预览" type="info" :closable="false">
            Excel 文件预览功能需要后端支持，请下载后查看
          </el-alert>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Search, Download, View, Delete } from '@element-plus/icons-vue'
import { getReports, generateReport, getDownloadUrl, deleteReportFile } from '@/api/report'
import { getClasses } from '@/api/course'
import { formatDate, formatFileSize } from '@/utils'

const loading = ref(false)
const showGenerateDialog = ref(false)
const showPreviewDialog = ref(false)
const generating = ref(false)
const generateFormRef = ref()
const previewReport = ref(null)

const searchForm = reactive({
  report_type: ''
})

const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const reports = ref([])
const classList = ref([])

const generateForm = reactive({
  report_type: '',
  class_id: null,
  class_ids: []
})

const generateRules = {
  report_type: [{ required: true, message: '请选择报表类型', trigger: 'change' }],
  class_id: [{ required: true, message: '请选择班级', trigger: 'change' }],
  class_ids: [{ required: true, message: '请选择班级', trigger: 'change' }]
}

// 加载报表列表
const loadReports = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize,
      report_type: searchForm.report_type || undefined
    }
    const res = await getReports(params)
    reports.value = res.data.results || []
    pagination.total = res.data.count || 0
  } catch (error) {
    console.error('加载报表列表失败:', error)
  } finally {
    loading.value = false
  }
}

// 加载班级列表
const loadClasses = async () => {
  try {
    const res = await getClasses()
    classList.value = res.data.results || []
  } catch (error) {
    console.error('加载班级列表失败:', error)
  }
}

// 生成报表
const handleGenerate = async () => {
  await generateFormRef.value.validate(async (valid) => {
    if (valid) {
      generating.value = true
      try {
        let data
        if (generateForm.report_type === 'merged_achievement') {
          data = {
            class_ids: generateForm.class_ids,
            report_type: 'merged_achievement'
          }
        } else {
          data = {
            class_id: generateForm.class_id,
            report_type: generateForm.report_type
          }
        }

        await generateReport(data)
        ElMessage.success('报表生成成功')
        showGenerateDialog.value = false
        loadReports()
      } catch (error) {
        console.error('生成报表失败:', error)
        ElMessage.error('生成报表失败')
      } finally {
        generating.value = false
      }
    }
  })
}

// 下载报表
const handleDownload = (row) => {
  const url = getDownloadUrl(row.id)
  const link = document.createElement('a')
  link.href = url
  link.download = row.file_name
  link.style.display = 'none'
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
}

// 预览报表
const handlePreview = (row) => {
  previewReport.value = row
  showPreviewDialog.value = true
}

// 获取预览 URL
const getPreviewUrl = (report) => {
  return getDownloadUrl(report.id)
}

// 删除报表
const handleDelete = (row) => {
  ElMessageBox.confirm(
    `确定要删除报表"${row.file_name}"吗？`,
    '提示',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(async () => {
    try {
      await deleteReportFile(row.id)
      ElMessage.success('删除成功')
      loadReports()
    } catch (error) {
      console.error('删除失败:', error)
      ElMessage.error('删除失败')
    }
  }).catch(() => {})
}

onMounted(() => {
  loadReports()
  loadClasses()
})
</script>

<style scoped lang="scss">
.report-list {
  .search-bar {
    margin-bottom: 20px;
  }

  .pagination-wrapper {
    margin-top: 20px;
    display: flex;
    justify-content: flex-end;
  }
}
</style>
