import { defineStore } from 'pinia'
import { ref } from 'vue'
import { farmApi, type Farm } from '@/api/farm'

export const useFarmStore = defineStore('farm', () => {
  // State
  const farms = ref<Farm[]>([])
  const currentFarm = ref<Farm | null>(null)
  const loading = ref(false)

  // Actions
  async function fetchFarms() {
    loading.value = true
    try {
      const response = await farmApi.getFarms({ limit: 100 })
      farms.value = response.items

      // Set current farm if not set
      if (!currentFarm.value && farms.value.length > 0) {
        currentFarm.value = farms.value[0]
      }
    } finally {
      loading.value = false
    }
  }

  async function fetchAllFarms() {
    farms.value = await farmApi.getAllFarms()

    if (!currentFarm.value && farms.value.length > 0) {
      currentFarm.value = farms.value[0]
    }
  }

  function setCurrentFarm(farm: Farm | null) {
    currentFarm.value = farm
  }

  function setCurrentFarmById(id: number) {
    currentFarm.value = farms.value.find((f) => f.id === id) || null
  }

  return {
    // State
    farms,
    currentFarm,
    loading,
    // Actions
    fetchFarms,
    fetchAllFarms,
    setCurrentFarm,
    setCurrentFarmById,
  }
})
