import { calculateScore, isAnswerCorrect } from './scoring'

function assertEqual<T>(actual: T, expected: T, message: string) {
  if (actual !== expected) throw new Error(`${message}: expected ${expected}, got ${actual}`)
}

function assertJsonEqual(actual: unknown, expected: unknown, message: string) {
  const actualJson = JSON.stringify(actual)
  const expectedJson = JSON.stringify(expected)
  if (actualJson !== expectedJson) throw new Error(`${message}: expected ${expectedJson}, got ${actualJson}`)
}

assertEqual(isAnswerCorrect(['B', 'A'], ['A', 'B']), true, 'answer order should not matter')
assertEqual(isAnswerCorrect(['A'], ['A', 'B']), false, 'partial multiple answer should be incorrect')
assertEqual(isAnswerCorrect(['A', 'A'], ['A']), false, 'duplicate selections should be incorrect')
assertJsonEqual(calculateScore(3, 2), {
  correctCount: 2,
  totalCount: 3,
  accuracy: 66.67,
  xp: 40,
  coins: 10
}, 'score should match backend rules')
