import { Text, View } from '@tarojs/components'
import { useState } from 'react'
import Taro, { useDidShow } from '@tarojs/taro'
import { request } from '../../services/api'
import './index.scss'

type Archive = { id: string; attempt_id?: string; title: string; period: string }

export default function ReportsPage() {
  const [items, setItems] = useState<Archive[]>([])
  useDidShow(() => { request<Archive[]>('/api/v1/study/reports', 'GET').then(setItems) })
  return <View className='page'><View className='surface'><Text className='state'>成长报告柜</Text><Text className='title'>每一张都有进步证据</Text>{items.length ? items.map((item) => <View className='item' key={item.id} onClick={() => Taro.navigateTo({ url: `/pages/history-detail/index?id=${item.attempt_id || item.id}` })}><Text>{item.title}</Text><Text className='muted'>{item.period}</Text></View>) : <Text className='muted'>报告会在完成闯关并保存后出现在这里。</Text>}</View></View>
}
