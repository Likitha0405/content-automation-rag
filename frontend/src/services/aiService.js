import api from './api'

export const askQuestion = (question) =>
  api.post('/ai/chat', { question }, { timeout: 150000 }).then((r) => r.data)