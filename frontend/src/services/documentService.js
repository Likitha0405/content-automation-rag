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
      timeout: 120000,
      onUploadProgress: (e) => onProgress(Math.round((e.loaded / (e.total || e.loaded)) * 100)),
    })
    .then((r) => r.data)
}