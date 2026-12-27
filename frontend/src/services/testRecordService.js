import api from './api'

export async function listRecords() {
  const response = await api.get('/test-records')
  return response.data
}

export async function createRecord(message) {
  const response = await api.post('/test-records', { message })
  return response.data
}