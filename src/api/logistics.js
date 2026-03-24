import request from './request'

export const getLogisticsDetail = (orderId) => request.get(`/logistics/${orderId}/`)
