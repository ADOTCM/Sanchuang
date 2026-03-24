import request from './request'

export const login = (data) => request.post('/auth/login/', data)
export const register = (data) => request.post('/auth/register/', data)
export const refreshToken = (data) => request.post('/auth/token/refresh/', data)
export const getUserProfile = () => request.get('/auth/profile/')
