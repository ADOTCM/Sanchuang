import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const refreshToken = ref(localStorage.getItem('refreshToken') || '')
  const username = ref(localStorage.getItem('username') || '')
  const role = ref(localStorage.getItem('role') || '')
  const isStaff = ref(localStorage.getItem('is_staff') === 'true')
  const isSuperuser = ref(localStorage.getItem('is_superuser') === 'true')

  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => isStaff.value || isSuperuser.value)

  const setToken = (newToken) => {
    token.value = newToken
    localStorage.setItem('token', newToken)
  }

  const setRefreshToken = (newToken) => {
    refreshToken.value = newToken
    localStorage.setItem('refreshToken', newToken)
  }

  const setUser = (user) => {
    username.value = user.username
    role.value = user.role || ''
    isStaff.value = !!user.is_staff
    isSuperuser.value = !!user.is_superuser
    localStorage.setItem('username', user.username)
    localStorage.setItem('role', user.role || '')
    localStorage.setItem('is_staff', user.is_staff ? 'true' : 'false')
    localStorage.setItem('is_superuser', user.is_superuser ? 'true' : 'false')
  }

  const logout = () => {
    token.value = ''
    refreshToken.value = ''
    username.value = ''
    role.value = ''
    isStaff.value = false
    isSuperuser.value = false
    localStorage.removeItem('token')
    localStorage.removeItem('refreshToken')
    localStorage.removeItem('username')
    localStorage.removeItem('role')
    localStorage.removeItem('is_staff')
    localStorage.removeItem('is_superuser')
  }

  return { token, refreshToken, username, role, isStaff, isSuperuser, isAdmin, isLoggedIn, setToken, setRefreshToken, setUser, logout }
})
