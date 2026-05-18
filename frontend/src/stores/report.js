import { defineStore } from 'pinia'
import { ref, computed, reactive } from 'vue'
import { getReports, generateReport, generateReportBatch, getDownloadUrl, deleteReportFile } from '@/api/report'

export const useReportStore = defineStore('report', () => {
  // 状态
  const reports = ref([])
  const loading = ref(false)
  const pagination = reactive({
    page: 1,
    pageSize: 20,
    total: 0
  })

  // 计算属性 - 按类型分组的报表
  const reportsByType = computed(() => {
    const grouped = {
      raw_scores: [],
      achievement: [],
      chart: [],
      merged_achievement: []
    }
    reports.value.forEach(report => {
      if (grouped[report.report_type]) {
        grouped[report.report_type].push(report)
      }
    })
    return grouped
  })

  // 获取报表列表
  const fetchReports = async (params = {}) => {
    loading.value = true
    try {
      const res = await getReports({
        page: pagination.page,
        page_size: pagination.pageSize,
        ...params
      })
      reports.value = res.data.results || []
      pagination.total = res.data.count || 0
      return res.data
    } catch (error) {
      console.error('获取报表列表失败:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  // 生成报表
  const generateReportAction = async (data) => {
    loading.value = true
    try {
      const res = await generateReport(data)
      await fetchReports()
      return res.data
    } catch (error) {
      console.error('生成报表失败:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  // 批量生成报表
  const generateBatchReportAction = async (classIds, reportType = 'merged_achievement') => {
    loading.value = true
    try {
      const res = await generateReportBatch({
        class_ids: classIds,
        report_type: reportType
      })
      await fetchReports()
      return res.data
    } catch (error) {
      console.error('批量生成报表失败:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  // 删除报表
  const deleteReportAction = async (reportId) => {
    try {
      await deleteReportFile(reportId)
      await fetchReports()
    } catch (error) {
      console.error('删除报表失败:', error)
      throw error
    }
  }

  // 下载报表
  const downloadReport = (report) => {
    const url = getDownloadUrl(report.id)
    const link = document.createElement('a')
    link.href = url
    link.download = report.file_name
    link.style.display = 'none'
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  }

  // 清空报表列表
  const clearReports = () => {
    reports.value = []
    pagination.page = 1
    pagination.total = 0
  }

  return {
    reports,
    reportsByType,
    loading,
    pagination,
    fetchReports,
    generateReportAction,
    generateBatchReportAction,
    deleteReportAction,
    downloadReport,
    clearReports
  }
})
