export interface ScoreResult {
  correctCount: number
  totalCount: number
  accuracy: number
  xp: number
  coins: number
}

export function isAnswerCorrect(selected: string[], answer: string[]): boolean {
  if (new Set(selected).size !== selected.length || selected.length !== answer.length) return false
  const expected = new Set(answer)
  return selected.every((key) => expected.has(key))
}

export function calculateScore(totalCount: number, correctCount: number): ScoreResult {
  const accuracy = totalCount > 0 ? Math.round((correctCount / totalCount) * 10000) / 100 : 0
  return {
    correctCount,
    totalCount,
    accuracy,
    xp: correctCount * 20,
    coins: correctCount * 5
  }
}

export function questionTypeLabel(type: 'single' | 'multiple' | 'judge'): string {
  return type === 'single' ? '单选题' : type === 'multiple' ? '多选题' : '判断题'
}
