import request from './request'

export const login = (payload) => request.post('/auth/login', payload)

export const sendEmailCode = (payload) => request.post('/auth/send_email_code', payload)

export const register = (payload) => request.post('/auth/register', payload)

export const logout = () => request.post('/auth/logout')
