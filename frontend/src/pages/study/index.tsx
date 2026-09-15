import { Button, Input, Text, View } from '@tarojs/components'
import { useState } from 'react'
import Taro, { useDidShow } from '@tarojs/taro'
import { getStudyPlan, request, updateStudyPlan } from '../../services/api'
import type { Statistics, StudyTask } from '../../types/learning'
import './index.scss'

export default function StudyPage() {
  const [statistics, setStatistics] = useState<Statistics | null>(null)
  const [tasks, setTasks] = useState<StudyTask[]>([])
  const [planTarget, setPlanTarget] = useState<number | null>(null)
  useDidShow(() => { request<Statistics>('/api/v1/study/statistics', 'GET').then(setStatistics).catch(() => setStatistics(null)); request<StudyTask[]>('/api/v1/study/tasks/current', 'GET').then(setTasks).catch(() => setTasks([])); getStudyPlan().then((plan) => setPlanTarget(plan.target_question_count)).catch(() => setPlanTarget(null)) })
  const complete = async (id: string) => { const task = await request<StudyTask>(`/api/v1/study/tasks/${id}/complete`, 'POST'); setTasks(tasks.map((item) => item.id === id ? task : item)) }
  const saveTarget = async () => { if (!planTarget || planTarget < 1) return; const plan = await updateStudyPlan({ target_question_count: planTarget, reminder_enabled: false, reminder_time: null }); setPlanTarget(plan.target_question_count) }
  return <View className='page'><View className='surface'><Text className='state'>我的学习档案</Text><Text className='title'>看见每一次学习积累</Text>{statistics && <View className='stats'><View><Text>{statistics.total_questions}</Text><Text>累计题目</Text></View><View><Text>{statistics.accuracy}%</Text><Text>正确率</Text></View><View><Text>{statistics.focus_minutes}m</Text><Text>专注</Text></View></View>}<Text className='section'>本周目标</Text>{planTarget !== null && <View className='task'><Input type='number' value={String(planTarget)} onInput={(event) => setPlanTarget(Number(event.detail.value))} /><Button onClick={saveTarget}>保存目标</Button></View>}<Text className='section'>今日复习任务</Text>{tasks.length ? tasks.map((task) => <View className='task' key={task.id}><Text>{task.title}</Text><Button disabled={task.status === 'completed'} onClick={() => complete(task.id)}>{task.status === 'completed' ? '已完成' : '完成'}</Button></View>) : <Text className='muted'>数据积累中，先完成一局闯关吧。</Text>}<Button className='secondary' onClick={() => Taro.navigateBack()}>返回</Button></View></View>
}
