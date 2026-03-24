import request from './request'

export const getPrediction = (productId) => request.get(`/predictions/${productId}/`)
export const getFactorAnalysis = () => request.get('/predictions/analysis/factors/')
