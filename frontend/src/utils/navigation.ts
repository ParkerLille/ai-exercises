import Taro from '@tarojs/taro'

import type { Quiz, QuizSession, Report } from '../types/domain'

const QUIZ_KEY = 'mvp_quiz_session'
const REPORT_KEY = 'mvp_report'

function submissionId(quizId: string): string {
  return `submission-${quizId}`
}

export function saveQuiz(quiz: Quiz) {
  Taro.setStorageSync(QUIZ_KEY, { quiz, records: [], client_submission_id: submissionId(quiz.quiz_id) } satisfies QuizSession)
  Taro.removeStorageSync(REPORT_KEY)
}

export function getQuizSession(): QuizSession | null {
  const value = Taro.getStorageSync<QuizSession>(QUIZ_KEY)
  return value?.quiz?.questions?.length ? value : null
}

export function saveRetryQuiz(quiz: Quiz) {
  saveQuiz(quiz)
}

export function saveQuizSession(session: QuizSession) {
  Taro.setStorageSync(QUIZ_KEY, {
    ...session,
    client_submission_id: session.client_submission_id || submissionId(session.quiz.quiz_id)
  })
}

export function getSubmissionId(session: QuizSession): string {
  return session.client_submission_id || submissionId(session.quiz.quiz_id)
}

export function saveReport(report: Report) {
  Taro.setStorageSync(REPORT_KEY, report)
}

export function getReport(): Report | null {
  const value = Taro.getStorageSync<Report>(REPORT_KEY)
  return value?.score_summary ? value : null
}

export const goHome = () => Taro.reLaunch({ url: '/pages/index/index' })
export const goQuiz = () => Taro.navigateTo({ url: '/pages/quiz/index' })
export const goReport = () => Taro.redirectTo({ url: '/pages/report/index' })
