import api from './api'

export const generateContent = (data) =>
  api.post('/content/generate', data, { timeout: 150000 }).then((r) => r.data)
export const saveDraft = (data) => api.post('/content/drafts', data).then((r) => r.data)
export const listDrafts = () => api.get('/content/drafts').then((r) => r.data)
export const listContent = (params) => api.get('/content', { params }).then((r) => r.data)
export const updateContent = (id, data) => api.put(`/content/${id}`, data).then((r) => r.data)
export const deleteContent = (id) => api.delete(`/content/${id}`)
export const changeContentStatus = (id, action, body) =>
  api.post(`/content/${id}/${action}`, body).then((r) => r.data)