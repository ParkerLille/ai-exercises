import Taro from '@tarojs/taro'

import type { ApiResponse, Quiz, QuizRequest, Report, ReportRequest } from '../types/domain'

declare const TARO_APP_API_BASE_URL: string

const API_BASE_URL = TARO_APP_API_BASE_URL.replace(/\/$/, '')

function errorMessage(error: unknown): string {
  if (error && typeof error === 'object' && 'errMsg' in error) return String(error.errMsg)
  return '网络请求失败，请稍后重试'
}

async function post<T>(path: string, data: unknown): Promise<T> {
  try {
    const response = await Taro.request<ApiResponse<T>>({
      url: `${API_BASE_URL}${path}`,
      method: 'POST',
      data,
      timeout: 60000,
      header: { 'content-type': 'application/json' }
    })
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

export const generateQuiz = (payload: QuizRequest) => post<Quiz>('/api/v1/quiz/generate', payload)
export const generateReport = (payload: ReportRequest) => post<Report>('/api/v1/report/generate', payload)
