import { Button, Text, Textarea, View } from '@tarojs/components'
import { useState } from 'react'
import { generateQuiz } from '../../services/api'
import { goQuiz, saveQuiz } from '../../utils/navigation'

import './index.scss'

export default function IndexPage() {
  const [topic, setTopic] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const submit = async () => {
    if (!topic.trim() || loading) return
    setLoading(true)
    setError('')
    try {
      const quiz = await generateQuiz({ user_input: topic.trim(), question_count: 5, difficulty: 'mixed' })
      saveQuiz(quiz)
      goQuiz()
    } catch (e) {
      setError(e instanceof Error ? e.message : '题库生成失败，请重试')
    } finally {
      setLoading(false)
    }
  }
  return <View className='page'><View className='top'><Text className='brand'>鱼皮 AI 闯关</Text><Text className='counter'>今天学点什么</Text></View><View className='surface'><Text className='state'>输入状态</Text><View className='coach'><View className='coach-image' /><Text className='speech'>今天学点什么？我负责把它变成题目。</Text></View><Text className='title'>把想学的知识，变成一场闯关</Text><Text className='muted'>写下一句话、一个主题，先从 5 道题开始。</Text><Textarea className='input' maxlength={120} value={topic} onInput={(event) => setTopic(event.detail.value)} placeholder='例如：RAG 是怎么让 AI 少胡说的？' /><Text className='count'>{topic.length} / 120</Text><View className='rule'><Text>本局设置{`\n`}5 题 · 单选、多选、判断 · 每题都有讲解</Text></View>{error && <View className='note error'><Text>{error}</Text></View>}<Button className='btn' onClick={submit} disabled={!topic.trim() || loading}>{loading ? '正在整理题库…' : '开始生成'}</Button></View></View>
}
