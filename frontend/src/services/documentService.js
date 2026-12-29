import api from './api'

export const listDocuments = (params) => api.get('/documents', { params }).then((r) => r.data)
export const getDocument = (id) => api.get(`/documents/${id}`).then((r) => r.data)
export const getDocumentText = (id) => api.get(`/documents/${id}/text`).then((r) => r.data)
export const deleteDocument = (id) => api.delete(`/documents/${id}`)

export function uploadDocument(file, onProgress) {
  const form = new FormData()
  form.append('file', file)
  return api
    .post('/documents/upload', form, {
      timeout: 180000,
      onUploadProgress: (e) => onProgress(Math.round((e.loaded / (e.total || e.loaded)) * 100)),
    })
    .then((r) => r.data)
}
export const processDocument = (id) =>
  api.post(`/documents/${id}/process`, null, { timeout: 180000 }).then((r) => r.data)
export const getProcessing = (id) => api.get(`/documents/${id}/processing`).then((r) => r.data)