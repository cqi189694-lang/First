import request from './request'

// 获取某个账号下的所有学生
export const getStudentsByUser = (userId) => request.get(`/students/by-user/${userId}`)

// 获取单个学生信息
export const getStudentById = (studentId) => request.get(`/students/${studentId}`)

// 创建学生
export const createStudent = (payload) => request.post('/students', payload)

// 更新学生信息
export const updateStudent = (studentId, payload) => request.put(`/students/${studentId}`, payload)
