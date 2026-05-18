import request from '@/utils/request'

/**
 * 获取课程列表
 * @param {Object} params - 查询参数
 * @returns {Promise}
 */
export function getCourses(params) {
  return request({
    url: '/courses/courses/',
    method: 'get',
    params
  })
}

/**
 * 获取课程详情
 * @param {number} id - 课程 ID
 * @returns {Promise}
 */
export function getCourse(id) {
  return request({
    url: `/courses/courses/${id}/`,
    method: 'get'
  })
}

/**
 * 创建课程
 * @param {Object} data - 课程数据
 * @returns {Promise}
 */
export function createCourse(data) {
  return request({
    url: '/courses/courses/',
    method: 'post',
    data
  })
}

/**
 * 更新课程
 * @param {number} id - 课程 ID
 * @param {Object} data - 课程数据
 * @returns {Promise}
 */
export function updateCourse(id, data) {
  return request({
    url: `/courses/courses/${id}/`,
    method: 'put',
    data
  })
}

/**
 * 删除课程
 * @param {number} id - 课程 ID
 * @returns {Promise}
 */
export function deleteCourse(id) {
  return request({
    url: `/courses/courses/${id}/`,
    method: 'delete'
  })
}

/**
 * 获取班级列表
 * @param {Object} params - 查询参数
 * @returns {Promise}
 */
export function getClasses(params) {
  return request({
    url: '/courses/classes/',
    method: 'get',
    params
  })
}

/**
 * 获取班级详情
 * @param {number} id - 班级 ID
 * @returns {Promise}
 */
export function getClass(id) {
  return request({
    url: `/courses/classes/${id}/`,
    method: 'get'
  })
}

/**
 * 创建班级
 * @param {Object} data - 班级数据
 * @returns {Promise}
 */
export function createClass(data) {
  return request({
    url: '/courses/classes/',
    method: 'post',
    data
  })
}

/**
 * 更新班级
 * @param {number} id - 班级 ID
 * @param {Object} data - 班级数据
 * @returns {Promise}
 */
export function updateClass(id, data) {
  return request({
    url: `/courses/classes/${id}/`,
    method: 'put',
    data
  })
}

/**
 * 删除班级
 * @param {number} id - 班级 ID
 * @returns {Promise}
 */
export function deleteClass(id) {
  return request({
    url: `/courses/classes/${id}/`,
    method: 'delete'
  })
}

/**
 * 获取课程目标列表
 * @param {Object} params - 查询参数
 * @returns {Promise}
 */
export function getObjectives(params) {
  return request({
    url: '/courses/objectives/',
    method: 'get',
    params
  })
}

/**
 * 获取课程目标详情
 * @param {number} id - 目标 ID
 * @returns {Promise}
 */
export function getObjective(id) {
  return request({
    url: `/courses/objectives/${id}/`,
    method: 'get'
  })
}

/**
 * 创建课程目标
 * @param {Object} data - 目标数据
 * @returns {Promise}
 */
export function createObjective(data) {
  return request({
    url: '/courses/objectives/',
    method: 'post',
    data
  })
}

/**
 * 更新课程目标
 * @param {number} id - 目标 ID
 * @param {Object} data - 目标数据
 * @returns {Promise}
 */
export function updateObjective(id, data) {
  return request({
    url: `/courses/objectives/${id}/`,
    method: 'put',
    data
  })
}

/**
 * 删除课程目标
 * @param {number} id - 目标 ID
 * @returns {Promise}
 */
export function deleteObjective(id) {
  return request({
    url: `/courses/objectives/${id}/`,
    method: 'delete'
  })
}

/**
 * 验证课程目标权重总和
 * @param {Object} data - 验证数据 { course_id, objectives }
 * @returns {Promise}
 */
export function validateObjectiveWeights(data) {
  return request({
    url: '/courses/objectives/validate_weights/',
    method: 'post',
    data
  })
}

/**
 * 获取考核项列表
 * @param {Object} params - 查询参数
 * @returns {Promise}
 */
export function getAssessmentItems(params) {
  return request({
    url: '/courses/assessment-items/',
    method: 'get',
    params
  })
}

/**
 * 获取考核项详情
 * @param {number} id - 考核项 ID
 * @returns {Promise}
 */
export function getAssessmentItem(id) {
  return request({
    url: `/courses/assessment-items/${id}/`,
    method: 'get'
  })
}

/**
 * 创建考核项
 * @param {Object} data - 考核项数据
 * @returns {Promise}
 */
export function createAssessmentItem(data) {
  return request({
    url: '/courses/assessment-items/',
    method: 'post',
    data
  })
}

/**
 * 更新考核项
 * @param {number} id - 考核项 ID
 * @param {Object} data - 考核项数据
 * @returns {Promise}
 */
export function updateAssessmentItem(id, data) {
  return request({
    url: `/courses/assessment-items/${id}/`,
    method: 'put',
    data
  })
}

/**
 * 删除考核项
 * @param {number} id - 考核项 ID
 * @returns {Promise}
 */
export function deleteAssessmentItem(id) {
  return request({
    url: `/courses/assessment-items/${id}/`,
    method: 'delete'
  })
}

/**
 * 获取学生列表
 * @param {Object} params - 查询参数
 * @returns {Promise}
 */
export function getStudents(params) {
  return request({
    url: '/courses/students/',
    method: 'get',
    params
  })
}

/**
 * 创建学生
 * @param {Object} data - 学生数据
 * @returns {Promise}
 */
export function createStudent(data) {
  return request({
    url: '/courses/students/',
    method: 'post',
    data
  })
}

/**
 * 更新学生
 * @param {number} id - 学生 ID
 * @param {Object} data - 学生数据
 * @returns {Promise}
 */
export function updateStudent(id, data) {
  return request({
    url: `/courses/students/${id}/`,
    method: 'put',
    data
  })
}

/**
 * 删除学生
 * @param {number} id - 学生 ID
 * @returns {Promise}
 */
export function deleteStudent(id) {
  return request({
    url: `/courses/students/${id}/`,
    method: 'delete'
  })
}
