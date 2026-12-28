import api from './api'

export const listUsers = (params) => api.get('/users', { params }).then((r) => r.data)
export const createUser = (data) => api.post('/users', data)
export const renameUser = (id, full_name) => api.put(`/users/${id}`, { full_name })
export const changeRole = (id, role) => api.patch(`/users/${id}/role`, { role })
export const changeStatus = (id, is_active) => api.patch(`/users/${id}/status`, { is_active })