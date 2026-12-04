import axios from 'axios'

const http = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: 30000,
})

export const fetchSummary = () => http.get('/dashboard/summary').then((response) => response.data)

export const fetchDatasets = () => http.get('/datasets').then((response) => response.data)

export const createDataset = (payload) =>
  http.post('/datasets', payload).then((response) => response.data)

export const deleteDataset = (id) => http.delete(`/datasets/${id}`)

export const fetchModels = () => http.get('/models').then((response) => response.data)

export const runPrediction = (payload) =>
  http.post('/predictions', payload).then((response) => response.data)

export const fetchPredictions = (limit = 20) =>
  http.get('/predictions', { params: { limit } }).then((response) => response.data)
