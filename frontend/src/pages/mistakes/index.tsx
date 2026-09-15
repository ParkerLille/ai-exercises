import { Button, Text, View } from '@tarojs/components'
import { useState } from 'react'
import Taro, { useDidShow } from '@tarojs/taro'
import { practiceMistakes, request } from '../../services/api'
import type { MistakeItem } from '../../types/learning'
import { saveQuiz } from '../../utils/navigation'
import './index.scss'

export default function MistakesPage() {
  const [items, setItems] = useState<MistakeItem[]>([])
  const [error, setError] = useState('')
  useDidShow(() => { request<MistakeItem[]>('/api/v1/learning/mistakes', 'GET').then(setItems).catch((e) => setError(e instanceof Error ? e.message : '加载失败')) })
  const markMastered = async (id: string) => { await request(`/api/v1/learning/mistakes/${id}`, 'PATCH', { status: 'mastered' }); setItems(items.map((item) => item.id === id ? { ...item, status: 'mastered' } : item)) }
  const practice = async () => { try { setError(''); const quiz = await practiceMistakes(items.filter((item) => item.status !== 'mastered').map((item) => item.id)); saveQuiz(quiz); await Taro.navigateTo({ url: '/pages/quiz/index' }) } catch (e) { setError(e instanceof Error ? e.message : '专项练习生成失败，请稍后重试') } }
  return <View className='page'><View className='surface'><Text className='state'>红笔重点区</Text><Text className='title'>错过一次，别错第二次</Text>{error && <Text className='error'>{error}</Text>}{items.length ? items.map((item) => <View className='item' key={item.id}><Text>{String(item.question.stem || '错题')}</Text><Text className='muted'>同类错 {item.wrong_count} 次 · {item.status}</Text>{item.status !== 'mastered' && <Button className='small' onClick={() => markMastered(item.id)}>标记已掌握</Button>}</View>) : <Text className='muted'>还没有错题，继续保持！</Text>}{items.filter((item) => item.status !== 'mastered').length >= 3 && <Button onClick={practice}>专项练习</Button>}<Button className='secondary' onClick={() => Taro.navigateBack()}>返回</Button></View></View>
}
