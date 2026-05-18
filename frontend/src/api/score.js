import request from '@/utils/request'

/**
 * 获取成绩列表
 * @param {Object} params - 查询参数
 * @returns {Promise}
 */
export function getScores(params) {
  return request({
    url: '/scores/scores/',
    method: 'get',
    params
  })
}

/**
 * 按班级获取成绩
 * @param {number} classId - 班级 ID
 * @returns {Promise}
 */
export function getScoresByClass(classId) {
  return request({
    url: '/scores/scores/by_class/',
    method: 'get',
    params: { class_id: classId }
  })
}

/**
 * 上传成绩文件
 * @param {FormData} formData - 文件数据
 * @returns {Promise}
 */
export function uploadScoreFile(formData) {
  return request({
    url: '/scores/uploads/upload/',
    method: 'post',
    data: formData,
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

/**
 * 预览上传文件
 * @param {number} recordId - 上传记录 ID
 * @returns {Promise}
 */
export function previewUploadFile(recordId) {
  return request({
    url: `/scores/uploads/${recordId}/preview/`,
    method: 'get'
  })
}

/**
 * 导入成绩数据
 * @param {number} recordId - 上传记录 ID
 * @param {Object} data - 导入数据 { column_mapping, score_data }
 * @returns {Promise}
 */
export function importScoreData(recordId, data) {
  return request({
    url: `/scores/uploads/${recordId}/import_data/`,
    method: 'post',
    data
  })
}

/**
 * 计算达成度
 * @param {number} classId - 班级 ID
 * @returns {Promise}
 */
export function calculateAchievement(classId) {
  return request({
    url: '/scores/uploads/calculate/',
    method: 'post',
    data: { class_id: classId }
  })
}

/**
 * 批量计算达成度
 * @param {number[]} classIds - 班级 ID 列表
 * @returns {Promise}
 */
export function calculateAchievementBatch(classIds) {
  return request({
    url: '/scores/uploads/calculate_batch/',
    method: 'post',
    data: { class_ids: classIds }
  })
}

/**
 * 获取达成度结果
 * @param {Object} params - 查询参数
 * @returns {Promise}
 */
export function getAchievements(params) {
  return request({
    url: '/scores/achievements/',
    method: 'get',
    params
  })
}

/**
 * 按班级获取达成度结果
 * @param {number} classId - 班级 ID
 * @returns {Promise}
 */
export function getAchievementsByClass(classId) {
  return request({
    url: '/scores/achievements/by_class/',
    method: 'get',
    params: { class_id: classId }
  })
}

/**
 * 获取达成度统计信息
 * @param {number} classId - 班级 ID
 * @returns {Promise}
 */
export function getAchievementStatistics(classId) {
  return request({
    url: '/scores/achievements/statistics/',
    method: 'get',
    params: { class_id: classId }
  })
}

/**
 * 获取上传记录
 * @param {Object} params - 查询参数
 * @returns {Promise}
 */
export function getUploadRecords(params) {
  return request({
    url: '/scores/uploads/',
    method: 'get',
    params
  })
}

/**
 * 获取默认转换规则
 * @returns {Promise}
 */
export function getDefaultConversionRules() {
  return request({
    url: '/scores/conversion-rules/default_rules/',
    method: 'get'
  })
}
