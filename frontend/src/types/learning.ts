export interface MistakeItem {
  id: string
  question: Record<string, unknown>
  wrong_count: number
  correct_count: number
  status: 'reviewing' | 'mastered' | 'snoozed'
}

export interface StudyPlan {
  id: string
  user_id: string
  target_question_count: number
  completed_question_count: number
  reminder_enabled: boolean
  reminder_time: string | null
}

export interface Statistics {
  total_questions: number
  correct_questions: number
  focus_minutes: number
  accuracy: number
  insufficient_data: boolean
}

export interface StudyTask {
  id: string
  title: string
  status: 'pending' | 'completed'
  completed_question_count: number
}

export interface AttemptSummary {
  id: string
  title: string
  status: 'passed' | 'review' | 'report_failed' | 'deleted'
  correct_count: number
  total_count: number
  accuracy: number
  xp_earned: number
  coins_earned: number
  completed_at: string
}

export interface AttemptDetail extends AttemptSummary {
  quiz: Record<string, unknown>
  answer_records: Record<string, unknown>[]
  report: { three_line_summary: string[] }
}
