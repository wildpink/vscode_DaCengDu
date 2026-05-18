import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getScores, getAchievements, getAchievementStatistics, calculateAchievement, uploadScoreFile, previewUploadFile } from '@/api/score'

export const useScoreStore = defineStore('score', () => {
  // 状态
  const scores = ref([])
  const achievements = ref([])
  const statistics = ref(null)
  const uploadRecord = ref(null)
  const previewData = ref(null)
  const loading = ref(false)

  // 获取成绩列表
  const fetchScores = async (params = {}) => {
    loading.value = true
    try {
      const res = await getScores(params)
      scores.value = res.data.results || []
      return res.data
    } catch (error) {
      console.error('获取成绩列表失败:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  // 按班级获取成绩
  const fetchScoresByClass = async (classId) => {
    loading.value = true
    try {
      const res = await getScores({ class_id: classId })
      scores.value = res.data.results || []
      return res.data
    } catch (error) {
      console.error('获取班级成绩失败:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  // 获取达成度结果
  const fetchAchievements = async (params = {}) => {
    loading.value = true
    try {
      const res = await getAchievements(params)
      achievements.value = res.data.results || []
      return res.data
    } catch (error) {
      console.error('获取达成度失败:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  // 获取统计信息
  const fetchStatistics = async (classId) => {
    try {
      const res = await getAchievementStatistics(classId)
      statistics.value = res.data
      return res.data
    } catch (error) {
      console.error('获取统计信息失败:', error)
      throw error
    }
  }

  // 计算达成度
  const calculateAchievementAction = async (classId) => {
    loading.value = true
    try {
      const res = await calculateAchievement(classId)
      // 重新获取数据
      await fetchAchievements({ class_id: classId })
      await fetchStatistics(classId)
      return res.data
    } catch (error) {
      console.error('计算达成度失败:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  // 上传成绩文件
  const uploadFileAction = async (file, classId) => {
    loading.value = true
    try {
      const formData = new FormData()
      formData.append('file', file)
      formData.append('class_id', classId)

      const res = await uploadScoreFile(formData)
      uploadRecord.value = res.data
      return res.data
    } catch (error) {
      console.error('上传文件失败:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  // 预览文件
  const fetchPreview = async (recordId) => {
    try {
      const res = await previewUploadFile(recordId)
      previewData.value = res.data
      return res.data
    } catch (error) {
      console.error('预览文件失败:', error)
      throw error
    }
  }

  // 清空数据
  const clearData = () => {
    scores.value = []
    achievements.value = []
    statistics.value = null
    uploadRecord.value = null
    previewData.value = null
  }

  return {
    scores,
    achievements,
    statistics,
    uploadRecord,
    previewData,
    loading,
    fetchScores,
    fetchScoresByClass,
    fetchAchievements,
    fetchStatistics,
    calculateAchievementAction,
    uploadFileAction,
    fetchPreview,
    clearData
  }
})
