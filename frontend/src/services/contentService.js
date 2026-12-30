import api from './api'

export const generateContent = (data) =>
  api.post('/content/generate', data, { timeout: 150000 }).then((r) => r.data)
export const saveDraft = (data) => api.post('/content/drafts', data).then((r) => r.data)
export const listDrafts = () => api.get('/content/drafts').then((r) => r.data)