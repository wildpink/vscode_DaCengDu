import request from '@/utils/request'

/**
 * 获取报表列表
 * @param {Object} params - 查询参数
 * @returns {Promise}
 */
export function getReports(params) {
  return request({
    url: '/reports/reports/',
    method: 'get',
    params
  })
}

/**
 * 生成报表
 * @param {Object} data - 报表生成数据 { class_id, report_type }
 * @returns {Promise}
 */
export function generateReport(data) {
  return request({
    url: '/reports/reports/generate/',
    method: 'post',
    data
  })
}

/**
 * 批量生成报表
 * @param {Object} data - 报表生成数据 { class_ids, report_type }
 * @returns {Promise}
 */
export function generateReportBatch(data) {
  return request({
    url: '/reports/reports/generate_batch/',
    method: 'post',
    data
  })
}

/**
 * 下载报表
 * @param {number} id - 报表 ID
 * @returns {string} 下载 URL
 */
export function getDownloadUrl(id) {
  return `/reports/reports/${id}/download/`
}

/**
 * 删除报表文件
 * @param {number} id - 报表 ID
 * @returns {Promise}
 */
export function deleteReportFile(id) {
  return request({
    url: `/reports/reports/${id}/delete_file/`,
    method: 'delete'
  })
}

/**
 * 发送邮件
 * @param {Object} data - 邮件数据 { report_id, to_email, subject, message }
 * @returns {Promise}
 */
export function sendEmailReport(data) {
  return request({
    url: '/reports/reports/send_email/',
    method: 'post',
    data
  })
}

/**
 * 获取数据共享列表
 * @param {Object} params - 查询参数
 * @returns {Promise}
 */
export function getDataSharings(params) {
  return request({
    url: '/reports/sharings/',
    method: 'get',
    params
  })
}

/**
 * 创建数据共享
 * @param {Object} data - 共享数据 { class_obj, shared_to, note }
 * @returns {Promise}
 */
export function createDataSharing(data) {
  return request({
    url: '/reports/sharings/',
    method: 'post',
    data
  })
}

/**
 * 撤销数据共享
 * @param {number} id - 共享 ID
 * @returns {Promise}
 */
export function revokeDataSharing(id) {
  return request({
    url: `/reports/sharings/${id}/revoke/`,
    method: 'post'
  })
}

/**
 * 获取我接收到的共享数据
 * @returns {Promise}
 */
export function getMySharedData() {
  return request({
    url: '/reports/sharings/my_shared/',
    method: 'get'
  })
}

/**
 * 获取我接收到的共享班级列表
 * @returns {Promise}
 */
export function getMySharedClasses() {
  return request({
    url: '/reports/sharings/my_shared_classes/',
    method: 'get'
  })
}
