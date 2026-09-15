import Taro from '@tarojs/taro'
import type { LoginResult, UserProfile } from '../types/user'
import { clearAuth, getAccessToken, saveAuth } from '../utils/auth-storage'
import { request } from './api'

export async function loginWithWechat(): Promise<UserProfile> {
  const result = await Taro.login()
  if (!result.code) throw new Error('微信登录失败，请重试')
  const login = await request<LoginResult>('/api/v1/auth/wechat/login', 'POST', { code: result.code })
  saveAuth(login.access_token, login.user)
  return login.user
}

export async function getCurrentUser(): Promise<UserProfile> {
  if (!getAccessToken()) throw new Error('请先登录')
  return request<UserProfile>('/api/v1/auth/me', 'GET')
}

export async function logout(): Promise<void> {
  if (getAccessToken()) await request<null>('/api/v1/auth/logout', 'POST')
  clearAuth()
}

export async function deleteAccount(): Promise<void> {
  await request<{ deleted: boolean }>('/api/v1/auth/account', 'DELETE')
  clearAuth()
}
