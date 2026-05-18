import request from '@/utils/request'

/**
 * 登录
 * @param {Object} data - 登录数据 { username, password }
 * @returns {Promise}
 */
export function login(data) {
  return request({
    url: '/auth/login/',
    method: 'post',
    data
  })
}

/**
 * 登出
 * @returns {Promise}
 */
export function logout() {
  return request({
    url: '/auth/logout/',
    method: 'post'
  })
}

/**
 * 获取当前用户信息
 * @returns {Promise}
 */
export function getUserInfo() {
  return request({
    url: '/auth/users/me/',
    method: 'get'
  })
}

/**
 * 修改密码
 * @param {Object} data - 密码数据 { old_password, new_password, new_password_confirm }
 * @returns {Promise}
 */
export function changePassword(data) {
  return request({
    url: '/auth/users/change_password/',
    method: 'post',
    data
  })
}

/**
 * 注册
 * @param {Object} data - 注册数据
 * @returns {Promise}
 */
export function register(data) {
  return request({
    url: '/auth/register/',
    method: 'post',
    data
  })
}

/**
 * 获取用户列表
 * @param {Object} params - 查询参数
 * @returns {Promise}
 */
export function getUsers(params) {
  return request({
    url: '/auth/users/',
    method: 'get',
    params
  })
}
