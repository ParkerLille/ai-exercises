import { Button, Text, View } from '@tarojs/components'
import Taro, { useDidShow, useRouter } from '@tarojs/taro'
import { useState } from 'react'
import { request } from '../../services/api'
import { saveRetryQuiz } from '../../utils/navigation'
import type { Quiz } from '../../types/domain'
import type { AttemptDetail } from '../../types/learning'
import './index.scss'

export default function HistoryDetailPage() {
  const { params } = useRouter()
  const [item, setItem] = useState<AttemptDetail | null>(null)
  useDidShow(() => { if (params.id) request<AttemptDetail>(`/api/v1/learning/attempts/${params.id}`, 'GET').then(setItem) })
  if (!item) return <View className='page'><Text className='muted'>正在加载历史报告…</Text></View>
  const retry = async () => { const quiz = await request<Quiz>(`/api/v1/learning/attempts/${item.id}/retry`, 'POST'); saveRetryQuiz(quiz); await Taro.navigateTo({ url: '/pages/quiz/index' }) }
  return <View className='page'><View className='surface'><Text className='state'>报告归档</Text><Text className='title'>{item.title}</Text><Text className='score'>{item.accuracy}%</Text><Text className='muted'>正确率 · {item.correct_count}/{item.total_count} 题</Text><Text className='section'>三句总结</Text>{item.report.three_line_summary.map((line) => <Text className='line' key={line}>• {line}</Text>)}<Button className='btn' onClick={retry}>重新练习</Button><Button className='secondary' onClick={() => Taro.navigateBack()}>返回</Button></View></View>
}
