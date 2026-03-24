import request from './request'

export const getTradeOrders = () => request.get('/trades/')
export const getTradeOrderDetail = (id) => request.get(`/trades/${id}/`)
export const createTradeOrder = (data) => request.post('/trades/', data)
export const updateTradeOrderStatus = (id, status) => request.put(`/trades/${id}/`, { status })
