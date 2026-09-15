import Taro from '@tarojs/taro'

const TOKEN_KEY = 'auth_access_token'
const USER_KEY = 'auth_user'

export function getAccessToken(): string | null {
  return Taro.getStorageSync(TOKEN_KEY) || null
}

export function saveAuth(accessToken: string, user: unknown): void {
  Taro.setStorageSync(TOKEN_KEY, accessToken)
  Taro.setStorageSync(USER_KEY, user)
}

export function getCachedUser<T>(): T | null {
  return Taro.getStorageSync(USER_KEY) || null
}

export function clearAuth(): void {
  Taro.removeStorageSync(TOKEN_KEY)
  Taro.removeStorageSync(USER_KEY)
}
