import request from './request'

// 分析错题
export const analyzeMistake = (mistakeId) => {
  return request({
    url: `/analyze/${mistakeId}`,
    method: 'post'
  })
}

