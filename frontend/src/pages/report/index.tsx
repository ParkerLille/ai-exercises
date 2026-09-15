import { Button, Text, View } from '@tarojs/components'
import { useState } from 'react'
import type { Report } from '../../types/domain'
import { archiveAttempt } from '../../services/api'
import { loginWithWechat } from '../../services/auth'
import { getAccessToken } from '../../utils/auth-storage'
import { getReport, getQuizSession, getSubmissionId, goHome } from '../../utils/navigation'
import './index.scss'

export default function ReportPage() {
  const report: Report | null = getReport()
  const [saved, setSaved] = useState(Boolean(getAccessToken()))
  const [error, setError] = useState('')
  if (!report) return <View className='page'><View className='surface'><Text className='state'>暂无报告</Text><Text className='muted'>完成一局闯关后，这里会出现你的复盘报告。</Text><Button className='btn error' onClick={goHome}>返回首页</Button></View></View>
  const save = async () => {   try { setError(''); if (!getAccessToken()) await loginWithWechat(); const session = getQuizSession(); if (!session) throw new Error('本局数据已失效，请重新开始'); await archiveAttempt({ client_submission_id: getSubmissionId(session), quiz: session.quiz, answer_records: session.records, report }); setSaved(true) } catch (e) { setError(e instanceof Error ? e.message : '保存失败，请重试') } }
  return <View className='page'><View className='top'><Text className='brand'>鱼皮 AI 闯关</Text><Text className='counter'>通关报告</Text></View><View className='surface'><Text className='state'>通关报告</Text><Text className='title'>这局知识装进书包了</Text><Text className='muted'>完成 {report.score_summary.total_count} 题，继续保持这份好奇心。</Text><View className='stats'><View className='stat'><Text className='strong'>{report.accuracy}%</Text><Text>正确率</Text></View><View className='stat'><Text className='strong'>+{report.score_summary.xp}</Text><Text>XP</Text></View><View className='stat'><Text className='strong'>+{report.score_summary.coins}</Text><Text>金币</Text></View></View><View className='rule'><Text className='eyebrow'>三句总结</Text>{report.three_line_summary.map((line) => <Text className='line' key={line}>• {line}</Text>)}</View><Text className='section'>掌握点</Text><View className='list'>{report.mastered_points.length ? report.mastered_points.map((point) => <View key={point}><Text>{point}</Text><Text className='tag'>已掌握</Text></View>) : <Text className='muted'>本局还没有完全掌握的知识点。</Text>}</View><Text className='section'>薄弱点</Text><View className='list'>{report.weak_points.length ? report.weak_points.map((point) => <View key={point}><Text>{point}</Text><Text className='tag weak'>需复习</Text></View>) : <Text className='muted'>没有明显薄弱点，做得很好。</Text>}</View><Text className='section'>学习建议</Text>{report.advice.map((item) => <Text className='line' key={item}>• {item}</Text>)}<View className='note'><Text>“{report.share_quote}”</Text></View>{error && <View className='note error'><Text>{error}</Text></View>}{!saved && <Button className='btn' onClick={save}>登录保存本局</Button>}<Button className='btn secondary' onClick={goHome}>再来一局</Button></View></View>
}
