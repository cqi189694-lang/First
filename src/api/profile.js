import request from './request'

// 获取学生画像
export const getStudentProfiles = (studentId, params) => {
  return request({
    url: `/profile/${studentId}`,
    method: 'get',
    params
  })
}

// 更新学生掌握度
export const updateMastery = (params) => {
  return request({
    url: '/profile/update',
    method: 'post',
    params
  })
}

// 获取学习曲线
export const getLearningCurve = (studentId, knowledgePoint) => {
  return request({
    url: `/profile/${studentId}/learning-curve`,
    method: 'get',
    params: { knowledge_point: knowledgePoint }
  })
}

// 获取薄弱知识点
export const getWeakPoints = (studentId, limit = 5) => {
  return request({
    url: `/profile/${studentId}/weak-points`,
    method: 'get',
    params: { limit }
  })
}

// 获取整体统计
export const getOverallStats = (studentId) => {
  return request({
    url: `/profile/${studentId}/stats`,
    method: 'get'
  })
}

