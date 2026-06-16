import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login as apiLogin, register as apiRegister, getUserInfo, getProfile } from '@/api/auth'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const userInfo = ref(null)
  const profile = ref(null)

  const isLoggedIn = computed(() => !!token.value)
  const isVip = computed(() => profile.value?.is_vip || false)

  async function login(credentials) {
    const data = await apiLogin(credentials)
    token.value = data.token
    userInfo.value = data.user
    localStorage.setItem('token', data.token)
    await fetchProfile()
    return data
  }

  async function register(userData) {
    const data = await apiRegister(userData)
    token.value = data.token
    userInfo.value = data.user
    localStorage.setItem('token', data.token)
    return data
  }

  async function fetchUserInfo() {
    if (!token.value) return
    try {
      const data = await getUserInfo()
      userInfo.value = data
    } catch (e) {
      console.error('获取用户信息失败', e)
    }
  }

  async function fetchProfile() {
    if (!token.value) return
    try {
      const data = await getProfile()
      profile.value = data
    } catch (e) {
      console.error('获取用户资料失败', e)
    }
  }

  function logout() {
    token.value = ''
    userInfo.value = null
    profile.value = null
    localStorage.removeItem('token')
  }

  return {
    token,
    userInfo,
    profile,
    isLoggedIn,
    isVip,
    login,
    register,
    fetchUserInfo,
    fetchProfile,
    logout
  }
})
