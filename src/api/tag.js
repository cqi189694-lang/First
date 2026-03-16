import request from './request'

// 创建标签
export const createTag = (data) => {
  return request({
    url: '/tags',
    method: 'post',
    data
  })
}

// 获取标签列表
export const getTags = () => {
  return request({
    url: '/tags',
    method: 'get'
  })
}

// 更新标签
export const updateTag = (tagId, data) => {
  return request({
    url: `/tags/${tagId}`,
    method: 'put',
    data
  })
}

// 删除标签
export const deleteTag = (tagId) => {
  return request({
    url: `/tags/${tagId}`,
    method: 'delete'
  })
}

// 给错题添加标签
export const addTagToMistake = (mistakeId, data) => {
  return request({
    url: `/tags/mistakes/${mistakeId}`,
    method: 'post',
    data
  })
}

// 从错题移除标签
export const removeTagFromMistake = (mistakeId, tagId) => {
  return request({
    url: `/tags/mistakes/${mistakeId}/${tagId}`,
    method: 'delete'
  })
}

// 获取错题的标签
export const getMistakeTags = (mistakeId) => {
  return request({
    url: `/tags/mistakes/${mistakeId}`,
    method: 'get'
  })
}
