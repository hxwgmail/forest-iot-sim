<template>
  <div class="min-h-screen p-8" style="background-color: #f0f2f5;">
    <div class="max-w-7xl mx-auto">
      <h1 class="text-4xl font-bold mb-8" style="color: #1a1a2e;">
        仿真运行
      </h1>

      <!-- Progress Bar -->
      <div class="bg-white rounded-lg shadow-lg p-6 mb-8">
        <div class="flex justify-between items-center mb-4">
          <h2 class="text-xl font-semibold" style="color: #1a1a2e;">
            仿真进度
          </h2>
          <span class="text-lg font-medium text-gray-600">
            第 {{ currentRound }} / {{ totalRounds }} 轮
          </span>
        </div>
        <div class="w-full bg-gray-200 rounded-full h-4">
          <div
            class="h-4 rounded-full transition-all duration-500"
            style="background-color: #16a085;"
            :style="{ width: progressPercent + '%' }"
          ></div>
        </div>
        <p class="text-right text-sm text-gray-500 mt-2">{{ progressPercent }}%</p>
      </div>

      <!-- Three Column Layout -->
      <div class="grid grid-cols-1 lg:grid-cols-3 gap-8 mb-8">
        <!-- Left: Node Status Card -->
        <div class="bg-white rounded-lg shadow-lg p-6">
          <h3 class="text-lg font-semibold mb-4" style="color: #1a1a2e;">
            节点状态
          </h3>
          <div class="space-y-4">
            <div class="flex justify-between items-center">
              <span class="text-gray-600">存活节点</span>
              <span class="text-2xl font-bold" style="color: #16a085;">
                {{ aliveNodes }}
              </span>
            </div>
            <div class="flex justify-between items-center">
              <span class="text-gray-600">死亡节点</span>
              <span class="text-2xl font-bold text-red-500">
                {{ deadNodes }}
              </span>
            </div>
            <div class="flex justify-between items-center">
              <span class="text-gray-600">总节点数</span>
              <span class="text-2xl font-bold text-gray-700">
                {{ totalNodes }}
              </span>
            </div>
          </div>
        </div>

        <!-- Middle: Network Topology Placeholder -->
        <div class="bg-white rounded-lg shadow-lg p-6 flex items-center justify-center">
          <div class="text-center text-gray-500">
            <div class="mb-4">
              <svg class="w-16 h-16 mx-auto text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 21a4 4 0 01-4-4V5a2 2 0 012-2h4a2 2 0 012 2v12a4 4 0 01-4 4zm0 0h12a2 2 0 002-2v-4a2 2 0 00-2-2h-2.343M11 7.343l1.657-1.657a2 2 0 012.828 0l2.829 2.829a2 2 0 010 2.828l-8.486 8.485M7 17h.01"></path>
              </svg>
            </div>
            <p class="font-medium">网络拓扑可视化</p>
            <p class="text-sm mt-2">（开发中）</p>
          </div>
        </div>

        <!-- Right: Energy Chart Placeholder -->
        <div class="bg-white rounded-lg shadow-lg p-6 flex items-center justify-center">
          <div class="text-center text-gray-500">
            <div class="mb-4">
              <svg class="w-16 h-16 mx-auto text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"></path>
              </svg>
            </div>
            <p class="font-medium">实时能耗曲线</p>
            <p class="text-sm mt-2">（开发中）</p>
          </div>
        </div>
      </div>

      <!-- View Result Button -->
      <div class="text-center">
        <button
          @click="viewResult"
          :disabled="!isCompleted"
          class="px-8 py-3 text-white font-semibold rounded-lg transition-all duration-300 hover:shadow-lg disabled:opacity-50 disabled:cursor-not-allowed"
          style="background-color: #16a085;"
        >
          {{ isCompleted ? '查看结果' : '仿真进行中...' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { simulationAPI } from '../api/simulation'

const route = useRoute()
const router = useRouter()

const taskId = route.params.id
const currentRound = ref(0)
const totalRounds = ref(2000)
const aliveNodes = ref(100)
const totalNodes = ref(100)
const isCompleted = ref(false)

const deadNodes = computed(() => totalNodes.value - aliveNodes.value)
const progressPercent = computed(() =>
  totalRounds.value > 0 ? Math.round((currentRound.value / totalRounds.value) * 100) : 0
)

let pollingInterval = null

const checkStatus = async () => {
  try {
    const response = await simulationAPI.getStatus(taskId)
    if (response.data.status === 'completed') {
      isCompleted.value = true
      currentRound.value = totalRounds.value
      if (pollingInterval) {
        clearInterval(pollingInterval)
      }

      // Fetch result to update stats
      const resultResp = await simulationAPI.getResult(taskId)
      const result = resultResp.data
      if (result.alive_nodes_per_round && result.alive_nodes_per_round.length > 0) {
        aliveNodes.value = result.alive_nodes_per_round[result.alive_nodes_per_round.length - 1]
      }
    }
  } catch (error) {
    console.error('Failed to check status:', error)
  }
}

const viewResult = () => {
  router.push(`/result/${taskId}`)
}

onMounted(() => {
  // Simulate progress (in real app, this would poll the backend)
  pollingInterval = setInterval(checkStatus, 2000)
})

onUnmounted(() => {
  if (pollingInterval) {
    clearInterval(pollingInterval)
  }
})
</script>
