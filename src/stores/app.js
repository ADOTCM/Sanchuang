import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useAppStore = defineStore('app', () => {
  const sidebarCollapsed = ref(false)
  const loading = ref(false)
  const currentPage = ref('dashboard')

  const toggleSidebar = () => {
    sidebarCollapsed.value = !sidebarCollapsed.value
  }

  const setLoading = (val) => {
    loading.value = val
  }

  return { sidebarCollapsed, loading, currentPage, toggleSidebar, setLoading }
})
