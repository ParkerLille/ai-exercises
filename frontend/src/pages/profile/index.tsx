import { Button, Text, View } from '@tarojs/components'
import { useState } from 'react'
import Taro, { useDidShow } from '@tarojs/taro'
import { deleteAccount, getCurrentUser, loginWithWechat, logout } from '../../services/auth'
import { getUserSummary } from '../../services/api'
import type { UserProfile } from '../../types/user'
import type { UserSummary } from '../../types/user'
import './index.scss'

export default function ProfilePage() {
  const [user, setUser] = useState<UserProfile | null>(null)
  const [summary, setSummary] = useState<UserSummary | null>(null)
  const [error, setError] = useState('')
  useDidShow(() => { getCurrentUser().then((value) => { setUser(value); return getUserSummary() }).then(setSummary).catch(() => { setUser(null); setSummary(null) }) })
  const login = async () => { try { setError(''); setUser(await loginWithWechat()) } catch (e) { setError(e instanceof Error ? e.message : '登录失败，请重试') } }
  const exit = async () => { await logout(); setUser(null) }
  const remove = async () => { const result = await Taro.showModal({ title: '删除账户', content: '账户和个人学习数据将被删除，且无法恢复。确定继续吗？' }); if (result.confirm) { try { await deleteAccount(); setUser(null) } catch (e) { setError(e instanceof Error ? e.message : '删除失败，请重试') } } }
  return <View className='page'><View className='surface'><Text className='state'>个人中心</Text><Text className='title'>{user ? `${user.nickname} 的学习空间` : '登录后保存你的学习足迹'}</Text>{user ? <><View className='stats'><View className='stat'><Text className='strong'>{summary?.streak_days ?? 0}</Text><Text>连续学习</Text></View><View className='stat'><Text className='strong'>{summary?.total_attempts ?? 0}</Text><Text>闯关次数</Text></View><View className='stat'><Text className='strong'>{summary?.accuracy ?? 0}%</Text><Text>正确率</Text></View></View><Button className='btn secondary' onClick={exit}>退出登录</Button><Button className='btn secondary' onClick={remove}>删除账户</Button></> : <Button className='btn' onClick={login}>微信登录</Button>}{error && <View className='note error'><Text>{error}</Text></View>}<Button className='btn secondary' onClick={() => Taro.navigateTo({ url: '/pages/index/index' })}>返回首页</Button></View></View>
}
