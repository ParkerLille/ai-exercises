export type Difficulty = 'easy' | 'medium' | 'hard'
export type QuizDifficulty = Difficulty | 'mixed'
export type QuestionType = 'single' | 'multiple' | 'judge'

export interface Option {
  key: string
  text: string
}

export interface Question {
  id: string
  type: QuestionType
  stem: string
  options: Option[]
  answer: string[]
  explanation: string
  knowledge_point: string
  difficulty: Difficulty
}

export interface Quiz {
  quiz_id: string
  title: string
  summary: string
  source_type: 'text'
  user_input: string
  questions: Question[]
}

export interface AnswerRecord {
  question_id: string
  selected_answers: string[]
  is_correct: boolean
  duration_ms: number
}

export interface ScoreSummary {
  correct_count: number
  total_count: number
  accuracy: number
  xp: number
  coins: number
}

export interface Report {
  accuracy: number
  mastered_points: string[]
  weak_points: string[]
  three_line_summary: [string, string, string]
  advice: string[]
  share_quote: string
  score_summary: ScoreSummary
}

export interface QuizSession {
  quiz: Quiz
  records: AnswerRecord[]
  client_submission_id?: string
}

export interface ApiResponse<T> {
  code: number
  message: string
  data: T
}

export interface QuizRequest {
  user_input: string
  question_count: number
  difficulty: QuizDifficulty
}

export interface ReportRequest {
  quiz_id: string
  topic: string
  questions: Question[]
  answer_records: AnswerRecord[]
}
