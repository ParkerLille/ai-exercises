import Taro from '@tarojs/taro'

import type { ApiResponse, Quiz, QuizRequest, Report, ReportRequest } from '../types/domain'
import type { StudyPlan } from '../types/learning'
import type { UserSummary } from '../types/user'
import { clearAuth, getAccessToken } from '../utils/auth-storage'

declare const TARO_APP_API_BASE_URL: string

const API_BASE_URL = TARO_APP_API_BASE_URL.replace(/\/$/, '')

function errorMessage(error: unknown): string {
  if (error && typeof error === 'object' && 'errMsg' in error) return String(error.errMsg)
  return '网络请求失败，请稍后重试'
}

export async function request<T>(path: string, method: 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE' = 'POST', data?: unknown): Promise<T> {
  try {
    const response = await Taro.request<ApiResponse<T>>({
      url: `${API_BASE_URL}${path}`,
      method,
      data,
      timeout: 60000,
      header: { 'content-type': 'application/json', ...(getAccessToken() ? { Authorization: `Bearer ${getAccessToken()}` } : {}) }
    })
    if (response.statusCode === 401) {
      clearAuth()
      throw new Error(response.data?.message || '登录状态已失效，请重新登录')
    }
    if (response.statusCode < 200 || response.statusCode >= 300) {
      throw new Error(response.data?.message || `请求失败（${response.statusCode}）`)
    }
    if (!response.data || response.data.code !== 0 || !response.data.data) {
      throw new Error(response.data?.message || '服务返回了无效数据')
    }
    return response.data.data
  } catch (error) {
    if (error instanceof Error) throw error
    throw new Error(errorMessage(error))
  }
}

export const generateQuiz = (payload: QuizRequest) => request<Quiz>('/api/v1/quiz/generate', 'POST', payload)
export const generateReport = (payload: ReportRequest) => request<Report>('/api/v1/report/generate', 'POST', payload)
export const archiveAttempt = (payload: { client_submission_id: string; quiz: Quiz; answer_records: ReportRequest['answer_records']; report: Report }) => request('/api/v1/learning/attempts/archive', 'POST', payload)
export const getStudyPlan = () => request<StudyPlan>('/api/v1/study/plans/current', 'GET')
export const updateStudyPlan = (payload: Pick<StudyPlan, 'target_question_count' | 'reminder_enabled' | 'reminder_time'>) => request<StudyPlan>('/api/v1/study/plans/current', 'PUT', payload)
export const getMistakeDetail = (mistakeId: string) => request('/api/v1/learning/mistakes/' + mistakeId, 'GET')
export const practiceMistakes = (mistakeIds?: string[], limit = 3) => request<Quiz>('/api/v1/learning/mistakes/practice', 'POST', { mistake_ids: mistakeIds, limit })
export const getUserSummary = () => request<UserSummary>('/api/v1/user/summary', 'GET')
