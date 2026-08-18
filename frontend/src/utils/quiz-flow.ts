import type { Question, QuizSession, ReportRequest } from '../types/domain'
import { isAnswerCorrect } from './scoring'

export function elapsedDuration(startedAt: number, finishedAt: number): number {
  return Math.max(0, finishedAt - startedAt)
}

export function appendAnswer(
  session: QuizSession,
  question: Question,
  selectedAnswers: string[],
  durationMs: number
): QuizSession {
  return {
    quiz: session.quiz,
    records: [
      ...session.records,
      {
        question_id: question.id,
        selected_answers: selectedAnswers,
        is_correct: isAnswerCorrect(selectedAnswers, question.answer),
        duration_ms: durationMs
      }
    ]
  }
}

export function buildReportPayload(session: QuizSession): ReportRequest {
  return {
    quiz_id: session.quiz.quiz_id,
    topic: session.quiz.user_input,
    questions: session.quiz.questions,
    answer_records: session.records
  }
}
