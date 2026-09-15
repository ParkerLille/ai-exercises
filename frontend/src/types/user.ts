export interface UserProfile {
  id: string
  nickname: string
  avatar_url: string | null
  xp: number
  coins: number
}

export interface UserSummary {
  total_attempts: number
  total_questions: number
  accuracy: number
  xp: number
  coins: number
  streak_days: number
  focus_minutes: number
  badge_count: number
}

export interface LoginResult {
  access_token: string
  expires_at: string
  user: UserProfile
}
