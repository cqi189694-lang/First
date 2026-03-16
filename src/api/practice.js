import request from './request'

// 推荐训练题目
export const recommendPractice = (mistakeId, params) => {
  return request({
    url: `/practice/recommend/${mistakeId}`,
    method: 'get',
    params
  })
}

// 提交练习结果
export const submitPracticeResult = (params) => {
  return request({
    url: '/practice/submit',
    method: 'post',
    params
  })
}

