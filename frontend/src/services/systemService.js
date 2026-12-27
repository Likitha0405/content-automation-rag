import api from './api'

export async function getHealth() {
  const response = await api.get('/health')
  return response.data
}

export async function getDatabaseHealth() {
  const response = await api.get('/health/database')
  return response.data
}

export async function getStatus() {
  const response = await api.get('/status')
  return response.data
}