<template>
  <div class="dashboard">
    <div class="page-header">
      <h2 class="page-title">欢迎，{{ userStore.realName }}</h2>
      <p class="page-subtitle">课程目标达成度计算系统</p>
    </div>

    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-value">{{ stats.courseCount }}</div>
          <div class="stat-label">课程数量</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card success">
          <div class="stat-value">{{ stats.classCount }}</div>
          <div class="stat-label">班级数量</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card warning">
          <div class="stat-value">{{ stats.studentCount }}</div>
          <div class="stat-label">学生总数</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card danger">
          <div class="stat-value">{{ stats.reportCount }}</div>
          <div class="stat-label">报表数量</div>
        </div>
      </el-col>
    </el-row>

    <!-- 快捷操作 -->
    <div class="card">
      <h3 class="card-title">快捷操作</h3>
      <el-row :gutter="20">
        <el-col :span="6">
          <div class="quick-action" @click="$router.push('/courses')">
            <el-icon :size="32" color="#409EFF"><Reading /></el-icon>
            <span>课程管理</span>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="quick-action" @click="$router.push('/score-upload')">
            <el-icon :size="32" color="#67C23A"><Upload /></el-icon>
            <span>成绩导入</span>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="quick-action" @click="$router.push('/achievement')">
            <el-icon :size="32" color="#E6A23C"><DataAnalysis /></el-icon>
            <span>达成度分析</span>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="quick-action" @click="$router.push('/reports')">
            <el-icon :size="32" color="#F56C6C"><Document /></el-icon>
            <span>报表中心</span>
          </div>
        </el-col>
      </el-row>
    </div>

    <!-- 最近课程 -->
    <div class="card">
      <div class="card-header">
        <h3 class="card-title">最近课程</h3>
        <el-button type="primary" link @click="$router.push('/courses')">查看全部</el-button>
      </div>
      <el-table :data="recentCourses" style="width: 100%">
        <el-table-column prop="course_code" label="课程代码" width="120" />
        <el-table-column prop="course_name" label="课程名称" />
        <el-table-column prop="semester" label="学期" width="100" />
        <el-table-column prop="class_count" label="班级数" width="80" />
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="$router.push(`/courses/${row.id}`)">
              查看详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { Reading, Upload, DataAnalysis, Document } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import { getCourses } from '@/api/course'
import { getReports } from '@/api/report'

const userStore = useUserStore()

// 统计数据
const stats = reactive({
  courseCount: 0,
  classCount: 0,
  studentCount: 0,
  reportCount: 0
})

// 最近课程
const recentCourses = ref([])

// 加载统计数据
const loadStats = async () => {
  try {
    // 获取课程数据
    const coursesRes = await getCourses({ page_size: 10 })
    stats.courseCount = coursesRes.data.count || 0
    recentCourses.value = coursesRes.data.results || []

    // 计算班级和学生总数
    let classCount = 0
    let studentCount = 0
    recentCourses.value.forEach(course => {
      classCount += course.class_count || 0
      studentCount += course.student_count || 0
    })
    stats.classCount = classCount
    stats.studentCount = studentCount

    // 获取报表数据
    const reportsRes = await getReports({ page_size: 1 })
    stats.reportCount = reportsRes.data.count || 0
  } catch (error) {
    console.error('加载统计数据失败:', error)
  }
}

onMounted(() => {
  loadStats()
})
</script>

<style scoped lang="scss">
.dashboard {
  .page-subtitle {
    color: #909399;
    margin: 0;
  }

  .stats-row {
    margin-bottom: 20px;
  }

  .card {
    margin-bottom: 20px;

    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 20px;
    }

    .card-title {
      font-size: 16px;
      font-weight: 600;
      color: #303133;
      margin: 0 0 20px 0;
    }
  }

  .quick-action {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 12px;
    padding: 30px 20px;
    background: #f5f7fa;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.3s;

    &:hover {
      background: #e6e8eb;
      transform: translateY(-2px);
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
    }

    span {
      font-size: 14px;
      color: #606266;
    }
  }
}
</style>
