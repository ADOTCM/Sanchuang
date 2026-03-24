import request from './request'

export const getProducts = (params = {}) => request.get('/products/', { params })
export const getMyProducts = () => request.get('/products/', { params: { mine: 1 } })
export const getProductDetail = (id) => request.get(`/products/${id}/`)
export const getPriceHistory = (id) => request.get(`/products/${id}/prices/`)
export const createProduct = (data) => request.post('/products/', data)
export const updateProduct = (id, data) => request.put(`/products/${id}/`, data)
export const deleteProduct = (id) => request.delete(`/products/${id}/`)
