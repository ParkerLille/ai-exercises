import { useEffect, useRef, useState } from 'react'
import { Button, Text, View } from '@tarojs/components'
import type { Question, QuizSession } from '../../types/domain'
import { archiveAttempt, generateReport } from '../../services/api'
import { getAccessToken } from '../../utils/auth-storage'
import { getQuizSession, getSubmissionId, goHome, goReport, saveQuizSession, saveReport } from '../../utils/navigation'
import { appendAnswer, buildReportPayload, elapsedDuration } from '../../utils/quiz-flow'
import { isAnswerCorrect, questionTypeLabel } from '../../utils/scoring'
import './index.scss'

export default function QuizPage() {
  const [session, setSession] = useState<QuizSession | null>(null)
  const [index, setIndex] = useState(0)
  const [selected, setSelected] = useState<string[]>([])
  const [submitted, setSubmitted] = useState(false)
  const [explanationOpen, setExplanationOpen] = useState(true)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const questionStartedAt = useRef(Date.now())
  const latestSession = useRef<QuizSession | null>(null)
  useEffect(() => {
    const storedSession = getQuizSession()
    latestSession.current = storedSession
    setSession(storedSession)
  }, [])
  useEffect(() => {
    questionStartedAt.current = Date.now()
  }, [index, session?.quiz.quiz_id])
  if (!session) return <View className='page'><View className='surface'><Text className='state'>暂无题库</Text><Text className='muted'>请先在首页输入想学习的主题。</Text><Button className='btn error' onClick={goHome}>返回首页</Button></View></View>
  const question: Question = session.quiz.questions[index]
  const toggle = (key: string) => { if (submitted) return; setSelected(question.type === 'single' || question.type === 'judge' ? [key] : selected.includes(key) ? selected.filter((item) => item !== key) : [...selected, key]) }
  const submit = async () => {
    if (!selected.length || submitted) return
    const nextSession = appendAnswer(
      session,
      question,
      selected,
      elapsedDuration(questionStartedAt.current, Date.now())
    )
    latestSession.current = nextSession
    saveQuizSession(nextSession)
    setSession(nextSession)
    setSubmitted(true)
  }
  const next = async () => {
    if (index < session.quiz.questions.length - 1) {
      questionStartedAt.current = Date.now()
      setIndex(index + 1)
      setSelected([])
      setSubmitted(false)
      setExplanationOpen(true)
      return
    }
    setLoading(true); setError('')
    try {
      const completedSession = latestSession.current || session
      const report = await generateReport(buildReportPayload(completedSession))
      saveReport(report)
      if (getAccessToken()) {
        await archiveAttempt({
          client_submission_id: getSubmissionId(completedSession),
          quiz: completedSession.quiz,
          answer_records: completedSession.records,
          report
        })
      }
      goReport()
    } catch (e) { setError(e instanceof Error ? e.message : '报告生成失败，请重试') } finally { setLoading(false) }
  }
  const correct = submitted && isAnswerCorrect(selected, question.answer)
  return <View className='page'><View className='top'><Text className='brand'>鱼皮 AI 闯关</Text><Text className='counter'>{index + 1} / {session.quiz.questions.length}</Text></View><View className='surface'><Text className='state'>题目作答</Text><Text className='eyebrow'>{session.quiz.title} · {questionTypeLabel(question.type)}</Text><View className='progress'><View style={{ width: `${((index + 1) / session.quiz.questions.length) * 100}%` }} /></View><Text className='question'>{question.stem}</Text>{question.options.map((option) => <Button key={option.key} className={`option ${selected.includes(option.key) ? 'selected' : ''} ${submitted && question.answer.includes(option.key) ? 'correct' : ''} ${submitted && selected.includes(option.key) && !question.answer.includes(option.key) ? 'wrong' : ''}`} onClick={() => toggle(option.key)}>{option.key}　{option.text}</Button>)}{submitted && <><View className={`note ${correct ? '' : 'error'}`}><Text>{correct ? '+20 XP　+5 金币' : '本题未得 XP'}{`\n`}{correct ? '你抓住了这道题的关键。' : '再看一眼正确选项，知识点会更牢。'}</Text></View><View className='explanation'><Button className={`explanation-toggle ${explanationOpen ? 'open' : ''}`} onClick={() => setExplanationOpen((open) => !open)} aria-expanded={explanationOpen}><View className='explanation-arrow' aria-hidden /><Text>{explanationOpen ? '收起讲解' : '展开这题的讲解'}</Text></Button>{explanationOpen && <Text className='explanation-text'>{question.explanation}</Text>}</View></>} {error && <View className='note error'><Text>{error}</Text></View>}<View className='actions'>{!submitted ? <Button className='btn' onClick={submit} disabled={!selected.length}>提交答案</Button> : <Button className='btn green' onClick={next} disabled={loading}>{loading ? '生成报告中…' : index < session.quiz.questions.length - 1 ? '下一题' : '查看报告'}</Button>}</View></View></View>
}
