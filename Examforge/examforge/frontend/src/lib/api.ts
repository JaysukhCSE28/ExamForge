import axios from 'axios'
import Cookies from 'js-cookie'
import toast from 'react-hot-toast'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export const api = axios.create({
  baseURL: `${API_URL}/api/v1`,
  headers: { 'Content-Type': 'application/json' },
})

// Auth interceptor
api.interceptors.request.use((config) => {
  const token = Cookies.get('access_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// Error interceptor
api.interceptors.response.use(
  (res) => res,
  (error) => {
    const msg = error.response?.data?.detail || 'Something went wrong'
    if (error.response?.status === 401) {
      Cookies.remove('access_token')
      window.location.href = '/auth/login'
    }
    return Promise.reject(error)
  }
)

// Auth
export const authAPI = {
  signup: (data: any) => api.post('/auth/signup', data),
  login: (data: any) => api.post('/auth/login', data),
  getMe: () => api.get('/auth/me'),
  updateMe: (data: any) => api.patch('/auth/me', data),
}

// Exam
export const examAPI = {
  start: (exam_type: string) => api.post('/exam/start', { exam_type }),
  getQuestions: (sessionId: number) => api.get(`/exam/${sessionId}/questions`),
  saveAnswer: (sessionId: number, data: any) => api.post(`/exam/${sessionId}/answer`, data),
  flagQuestion: (sessionId: number, data: any) => api.post(`/exam/${sessionId}/flag`, data),
  submit: (sessionId: number, timeRemaining: number) =>
    api.post(`/exam/${sessionId}/submit`, { session_id: sessionId, time_remaining_seconds: timeRemaining }),
  reportViolation: (sessionId: number, type: string) =>
    api.post(`/exam/${sessionId}/violation`, null, { params: { violation_type: type } }),
  getHistory: () => api.get('/exam/history'),
}

// Questions
export const questionAPI = {
  list: (params: any) => api.get('/questions', { params }),
  create: (data: any) => api.post('/questions', data),
  update: (id: number, data: any) => api.put(`/questions/${id}`, data),
  delete: (id: number) => api.delete(`/questions/${id}`),
  approve: (id: number) => api.patch(`/questions/${id}/approve`),
  getSubjects: (examType: string) => api.get(`/questions/subjects/${examType}`),
  getTopics: (examType: string, subject: string) =>
    api.get(`/questions/topics/${examType}/${subject}`),
}

// Analytics
export const analyticsAPI = {
  getDashboard: () => api.get('/analytics/dashboard'),
  getSubject: (subject: string) => api.get(`/analytics/subject/${subject}`),
}

// AI
export const aiAPI = {
  explain: (questionId: number) => api.post('/ai/explain', { question_id: questionId }),
  generateQuestions: (data: any) => api.post('/ai/generate-questions', data),
  predictDifficulty: (data: any) => api.post('/ai/predict-difficulty', data),
  performanceAnalysis: () => api.get('/ai/performance-analysis'),
}

// Admin
export const adminAPI = {
  getStats: () => api.get('/admin/stats'),
  getUsers: () => api.get('/admin/users'),
  toggleUser: (userId: number) => api.patch(`/admin/users/${userId}/toggle-active`),
  getPendingQuestions: () => api.get('/admin/pending-questions'),
  bulkApprove: (ids: number[]) => api.post('/admin/bulk-approve', ids),
  importScraped: (questions: any[]) => api.post('/admin/import-scraped', questions),
}
