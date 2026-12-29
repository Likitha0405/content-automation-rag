import api from './api'

export const semanticSearch = (body) =>
  api.post('/search/semantic', body, { timeout: 120000 }).then((r) => r.data)