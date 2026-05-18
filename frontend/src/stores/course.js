import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getCourses, getClasses, getCourse, createCourse, updateCourse, deleteCourse } from '@/api/course'

export const useCourseStore = defineStore('course', () => {
  // 状态
  const courses = ref([])
  const currentCourse = ref(null)
  const classes = ref([])
  const loading = ref(false)

  // 获取课程列表
  const fetchCourses = async (params = {}) => {
    loading.value = true
    try {
      const res = await getCourses(params)
      courses.value = res.data.results || []
      return res.data
    } catch (error) {
      console.error('获取课程列表失败:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  // 获取课程详情
  const fetchCourseDetail = async (courseId) => {
    loading.value = true
    try {
      const res = await getCourse(courseId)
      currentCourse.value = res.data
      return res.data
    } catch (error) {
      console.error('获取课程详情失败:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  // 创建课程
  const createCourseAction = async (data) => {
    try {
      const res = await createCourse(data)
      await fetchCourses()
      return res.data
    } catch (error) {
      console.error('创建课程失败:', error)
      throw error
    }
  }

  // 更新课程
  const updateCourseAction = async (courseId, data) => {
    try {
      const res = await updateCourse(courseId, data)
      await fetchCourses()
      return res.data
    } catch (error) {
      console.error('更新课程失败:', error)
      throw error
    }
  }

  // 删除课程
  const deleteCourseAction = async (courseId) => {
    try {
      await deleteCourse(courseId)
      await fetchCourses()
    } catch (error) {
      console.error('删除课程失败:', error)
      throw error
    }
  }

  // 获取班级列表
  const fetchClasses = async (params = {}) => {
    try {
      const res = await getClasses(params)
      classes.value = res.data.results || []
      return res.data
    } catch (error) {
      console.error('获取班级列表失败:', error)
      throw error
    }
  }

  // 清空当前课程
  const clearCurrentCourse = () => {
    currentCourse.value = null
  }

  return {
    courses,
    currentCourse,
    classes,
    loading,
    fetchCourses,
    fetchCourseDetail,
    createCourseAction,
    updateCourseAction,
    deleteCourseAction,
    fetchClasses,
    clearCurrentCourse
  }
})
