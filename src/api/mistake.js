import request from './request'

// 创建错题
export const createMistake = (data, studentId) => {
  return request({
    url: '/mistake/',
    method: 'post',
    data,
    params: { student_id: studentId }
  })
}

// 获取错题列表
export const getMistakeList = (params) => {
  return request({
    url: '/mistake/',
    method: 'get',
    params
  })
}

// 获取错题详情
export const getMistake = (id) => {
  return request({
    url: `/mistake/${id}`,
    method: 'get'
  })
}

