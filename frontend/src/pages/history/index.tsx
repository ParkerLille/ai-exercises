import { Button, Text, View } from '@tarojs/components'
import { useState } from 'react'
import Taro, { useDidShow } from '@tarojs/taro'
import { request } from '../../services/api'
import type { AttemptSummary } from '../../types/learning'
import './index.scss'

export default function HistoryPage() {
  const [items, setItems] = useState<AttemptSummary[]>([])
  const [status, setStatus] = useState<'all' | 'passed' | 'review'>('all')
  const [error, setError] = useState('')
  const load = (nextStatus = status) => { setError(''); request<AttemptSummary[]>(`/api/v1/learning/attempts?status=${nextStatus}`, 'GET').then(setItems).catch((e) => setError(e instanceof Error ? e.message : '历史记录加载失败，请重试')) }
  useDidShow(() => { load() })
  return <View className='page'><View className='surface'><Text className='state'>闯关脚印</Text><Text className='title'>翻翻以前打过的关</Text><View className='tabs'><Button onClick={() => { setStatus('all'); load('all') }}>全部</Button><Button onClick={() => { setStatus('passed'); load('passed') }}>已通关</Button><Button onClick={() => { setStatus('review'); load('review') }}>可重练</Button></View>{error && <Text className='error'>{error}</Text>}{items.length ? items.map((item) => <View className='item' key={item.id} onClick={() => Taro.navigateTo({ url: `/pages/history-detail/index?id=${item.id}` })}><View><Text>{item.title}</Text><Text className='muted'>{item.completed_at}</Text></View><Text>{item.accuracy}%</Text></View>) : <Text className='muted'>还没有历史记录，完成首关后会显示在这里。</Text>}</View></View>
}
