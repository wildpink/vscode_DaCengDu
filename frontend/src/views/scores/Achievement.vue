<template>
  <div class="achievement">
    <div class="page-header">
      <h2 class="page-title">达成度分析</h2>
    </div>

    <!-- 选择班级 -->
    <div class="card">
      <el-form :inline="true">
        <el-form-item label="选择班级">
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
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :icon="DataAnalysis" @click="handleCalculate" :loading="calculating">
            计算达成度
          </el-button>
        </el-form-item>
      </el-form>
    </div>

    <!-- 统计概览 -->
    <div class="card" v-if="statistics">
      <h3 class="card-title">统计概览</h3>
      <el-row :gutter="20">
        <el-col :span="6">
          <div class="stat-card success">
            <div class="stat-value">{{ (statistics.total_avg * 100).toFixed(2) }}%</div>
            <div class="stat-label">总达成度平均</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-card warning">
            <div class="stat-value">{{ statistics.student_count }}</div>
            <div class="stat-label">学生总数</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-card danger">
            <div class="stat-value">{{ statistics.pass_rate }}%</div>
            <div class="stat-label">及格率</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-card">
            <div class="stat-value">{{ statistics.objective_count }}</div>
            <div class="stat-label">课程目标数</div>
          </div>
        </el-col>
      </el-row>
    </div>

    <!-- 课程目标达成度 -->
    <div class="card" v-if="statistics">
      <h3 class="card-title">各课程目标达成度</h3>
      <el-table :data="statistics.objective_stats" border style="width: 100%">
        <el-table-column prop="objective_name" label="课程目标" />
        <el-table-column label="平均达成度" width="150">
          <template #default="{ row }">
            <el-tag :type="getAchievementType(row.avg_achievement)">
              {{ (row.avg_achievement * 100).toFixed(2) }}%
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="目标权重" width="100">
          <template #default="{ row }">
            {{ row.objective_weight }}%
          </template>
        </el-table-column>
        <el-table-column label="达成人数分布" width="250">
          <template #default="{ row }">
            <el-progress
              :percentage="row.pass_rate * 100"
              :color="getProgressColor(row.pass_rate)"
              :text="`${Math.round(row.pass_rate * 100)}% 达成`"
            />
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 达成度散点图 -->
    <div class="card" v-if="chartData">
      <h3 class="card-title">达成度分布图</h3>
      <div ref="chartRef" style="width: 100%; height: 400px"></div>
    </div>

    <!-- 学生达成度详情 -->
    <div class="card" v-if="studentAchievements">
      <h3 class="card-title">学生达成度详情</h3>
      <div style="margin-bottom: 15px">
        <el-input
          v-model="searchKeyword"
          placeholder="搜索学号或姓名"
          style="width: 300px"
          clearable
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
      </div>
      <el-table :data="filteredStudents" border style="width: 100%">
        <el-table-column prop="student_no" label="学号" width="120" />
        <el-table-column prop="student_name" label="姓名" width="120" />
        <el-table-column prop="total_achievement" label="总达成度" width="120">
          <template #default="{ row }">
            <el-tag :type="getAchievementType(row.total_achievement)">
              {{ (row.total_achievement * 100).toFixed(2) }}%
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="score_rate" label="得分率" width="100">
          <template #default="{ row }">
            {{ (row.score_rate * 100).toFixed(2) }}%
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="viewStudentDetail(row)">
              查看详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      <div style="margin-top: 15px; text-align: center">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next"
          :total="pagination.total"
          @size-change="handleSizeChange"
          @current-change="handlePageChange"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { Search, DataAnalysis } from '@element-plus/icons-vue'
import * as echarts from 'echarts'
import { getClasses, getCourse } from '@/api/course'
import { getAchievements, getAchievementStatistics, calculateAchievement } from '@/api/score'

const selectedClassId = ref(null)
const classes = ref([])
const calculating = ref(false)
const statistics = ref(null)
const studentAchievements = ref([])
const chartRef = ref(null)
const searchKeyword = ref('')
let chartInstance = null

const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

// 过滤后的学生列表
const filteredStudents = computed(() => {
  if (!searchKeyword.value) {
    return studentAchievements.value
  }
  const keyword = searchKeyword.value.toLowerCase()
  return studentAchievements.value.filter(
    student =>
      student.student_no.toLowerCase().includes(keyword) ||
      student.student_name.toLowerCase().includes(keyword)
  )
})

// 加载班级列表
const loadClasses = async () => {
  try {
    const res = await getClasses()
    classes.value = res.data.results || []
  } catch (error) {
    console.error('加载班级列表失败:', error)
  }
}

// 处理班级选择
const handleClassChange = async () => {
  if (!selectedClassId.value) {
    statistics.value = null
    studentAchievements.value = []
    return
  }

  // 加载达成度数据
  await loadAchievements()
}

// 加载达成度数据
const loadAchievements = async () => {
  try {
    // 加载统计信息
    const statsRes = await getAchievementStatistics(selectedClassId.value)
    statistics.value = statsRes.data

    // 加载学生达成度列表
    const res = await getAchievements({
      class_id: selectedClassId.value,
      page: pagination.page,
      page_size: pagination.pageSize
    })
    studentAchievements.value = res.data.results || []
    pagination.total = res.data.count || 0

    // 计算及格率（在加载学生数据之后）
    if (studentAchievements.value.length > 0) {
      const passCount = studentAchievements.value.filter(
        s => s.total_achievement >= 0.6
      ).length
      statistics.value.pass_rate = (passCount / studentAchievements.value.length * 100).toFixed(2)
    }

    // 渲染图表
    nextTick(() => {
      renderChart()
    })
  } catch (error) {
    console.error('加载达成度数据失败:', error)
  }
}

// 计算达成度
const handleCalculate = async () => {
  if (!selectedClassId.value) {
    ElMessage.warning('请先选择班级')
    return
  }

  calculating.value = true
  try {
    await calculateAchievement(selectedClassId.value)
    ElMessage.success('计算完成')
    await loadAchievements()
  } catch (error) {
    console.error('计算失败:', error)
    ElMessage.error('计算失败')
  } finally {
    calculating.value = false
  }
}

// 渲染图表
const renderChart = () => {
  if (!chartRef.value) return

  if (chartInstance) {
    chartInstance.dispose()
  }
  chartInstance = echarts.init(chartRef.value)

  const option = {
    title: {
      text: '学生达成度分布',
      left: 'center'
    },
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c}%'
    },
    xAxis: {
      type: 'category',
      data: studentAchievements.value.map(s => s.student_name),
      axisLabel: {
        rotate: 45
      }
    },
    yAxis: {
      type: 'value',
      name: '达成度',
      max: 100,
      axisLabel: {
        formatter: '{value}%'
      }
    },
    series: [
      {
        name: '达成度',
        type: 'scatter',
        data: studentAchievements.value.map((s, index) => ({
          value: [index, s.total_achievement * 100],
          name: s.student_name,
          itemStyle: {
            color: getChartColor(s.total_achievement)
          }
        })),
        symbolSize: 10
      }
    ],
    visualMap: {
      min: 0,
      max: 100,
      dimension: 1,
      pieces: [
        { gt: 0, lte: 60, color: '#F56C6C' },
        { gt: 60, lte: 70, color: '#E6A23C' },
        { gt: 70, lte: 80, color: '#FFF2CC' },
        { gt: 80, lte: 100, color: '#67C23A' }
      ],
      outOfRange: {
        color: '#999'
      }
    }
  }

  chartInstance.setOption(option)
}

// 获取达成度类型
const getAchievementType = (value) => {
  if (value >= 0.8) return 'success'
  if (value >= 0.7) return ''
  if (value >= 0.6) return 'warning'
  return 'danger'
}

// 获取进度条颜色
const getProgressColor = (rate) => {
  if (rate >= 0.8) return '#67C23A'
  if (rate >= 0.6) return '#E6A23C'
  return '#F56C6C'
}

// 获取图表颜色
const getChartColor = (value) => {
  if (value >= 0.8) return '#67C23A'
  if (value >= 0.7) return '#E6A23C'
  if (value >= 0.6) return '#F56C6C'
  return '#909399'
}

// 分页大小改变
const handleSizeChange = (size) => {
  pagination.pageSize = size
  loadAchievements()
}

// 页码改变
const handlePageChange = (page) => {
  pagination.page = page
  loadAchievements()
}

// 查看学生详情
const viewStudentDetail = (student) => {
  ElMessage.info(`查看学生 ${student.student_name} 的详情`)
  // TODO: 实现学生详情弹窗
}

onMounted(() => {
  loadClasses()
})

onUnmounted(() => {
  if (chartInstance) {
    chartInstance.dispose()
    chartInstance = null
  }
})
</script>

<style scoped lang="scss">
.achievement {
  .stat-card {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: #fff;
    padding: 20px;
    border-radius: 8px;
    text-align: center;

    &.success {
      background: linear-gradient(135deg, #67C23A 0%, #85ce61 100%);
    }

    &.warning {
      background: linear-gradient(135deg, #E6A23C 0%, #f0c78a 100%);
    }

    &.danger {
      background: linear-gradient(135deg, #F56C6C 0%, #f89898 100%);
    }

    .stat-value {
      font-size: 24px;
      font-weight: 600;
      margin-bottom: 8px;
    }

    .stat-label {
      font-size: 14px;
      opacity: 0.9;
    }
  }

  .card-title {
    font-size: 16px;
    font-weight: 600;
    color: #303133;
    margin: 0 0 20px 0;
  }
}
</style>
