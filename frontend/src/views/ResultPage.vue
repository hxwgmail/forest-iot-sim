<template>
  <div class="min-h-screen p-8" style="background-color: #f0f2f5;">
    <div class="max-w-7xl mx-auto">
      <h1 class="text-4xl font-bold mb-8" style="color: #1a1a2e;">
        仿真结果分析
      </h1>

      <!-- Tab Navigation -->
      <div class="bg-white rounded-t-lg shadow-lg">
        <div class="flex border-b">
          <button
            v-for="tab in tabs"
            :key="tab.id"
            @click="activeTab = tab.id"
            class="flex-1 px-6 py-4 font-semibold transition-all duration-200"
            :class="{
              'border-b-4 text-white': activeTab === tab.id,
              'text-gray-600 hover:text-gray-800': activeTab !== tab.id
            }"
            :style="activeTab === tab.id ? { borderColor: '#16a085', backgroundColor: '#1a1a2e' } : {}"
          >
            {{ tab.name }}
          </button>
        </div>
      </div>

      <!-- Tab Content -->
      <div class="bg-white rounded-b-lg shadow-lg p-8">
        <!-- Tab 1: Overview -->
        <div v-if="activeTab === 'overview'">
          <h2 class="text-2xl font-semibold mb-6" style="color: #1a1a2e;">
            关键指标概览
          </h2>
          <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            <!-- FND Round -->
            <div class="bg-gradient-to-br from-blue-50 to-blue-100 rounded-lg p-6 border-l-4 border-blue-500">
              <h3 class="text-sm font-medium text-blue-800 mb-2">FND 轮次</h3>
              <p class="text-3xl font-bold text-blue-900">{{ result.fnd_round }}</p>
              <p class="text-xs text-blue-600 mt-1">First Node Dead</p>
            </div>

            <!-- LND Round -->
            <div class="bg-gradient-to-br from-purple-50 to-purple-100 rounded-lg p-6 border-l-4 border-purple-500">
              <h3 class="text-sm font-medium text-purple-800 mb-2">LND 轮次</h3>
              <p class="text-3xl font-bold text-purple-900">{{ result.lnd_round }}</p>
              <p class="text-xs text-purple-600 mt-1">Last Node Dead</p>
            </div>

            <!-- Packet Loss Rate -->
            <div class="bg-gradient-to-br from-red-50 to-red-100 rounded-lg p-6 border-l-4 border-red-500">
              <h3 class="text-sm font-medium text-red-800 mb-2">丢包率</h3>
              <p class="text-3xl font-bold text-red-900">{{ packetLossRate }}%</p>
              <p class="text-xs text-red-600 mt-1">
                {{ result.packets_dropped }} / {{ result.packets_delivered + result.packets_dropped }}
              </p>
            </div>

            <!-- Average Delay -->
            <div class="bg-gradient-to-br from-green-50 to-green-100 rounded-lg p-6 border-l-4 border-green-500">
              <h3 class="text-sm font-medium text-green-800 mb-2">平均延迟</h3>
              <p class="text-3xl font-bold text-green-900">{{ result.avg_delay.toFixed(3) }}</p>
              <p class="text-xs text-green-600 mt-1">毫秒 (ms)</p>
            </div>

            <!-- Throughput -->
            <div class="bg-gradient-to-br from-yellow-50 to-yellow-100 rounded-lg p-6 border-l-4 border-yellow-500">
              <h3 class="text-sm font-medium text-yellow-800 mb-2">吞吐量</h3>
              <p class="text-3xl font-bold text-yellow-900">{{ (result.throughput / 1000).toFixed(2) }}</p>
              <p class="text-xs text-yellow-600 mt-1">kbps</p>
            </div>

            <!-- Rounds Completed -->
            <div class="rounded-lg p-6 border-l-4" style="background: linear-gradient(to bottom right, #f0fdf4, #dcfce7); border-color: #16a085;">
              <h3 class="text-sm font-medium mb-2" style="color: #1a1a2e;">完成轮次</h3>
              <p class="text-3xl font-bold" style="color: #16a085;">{{ result.rounds_completed }}</p>
              <p class="text-xs text-gray-600 mt-1">总轮次</p>
            </div>
          </div>
        </div>

        <!-- Tab 2: Energy Analysis -->
        <div v-if="activeTab === 'energy'" class="text-center py-16">
          <div class="mb-4">
            <svg class="w-24 h-24 mx-auto text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 12l3-3 3 3 4-4M8 21l4-4 4 4M3 4h18M4 4h16v12a1 1 0 01-1 1H5a1 1 0 01-1-1V4z"></path>
            </svg>
          </div>
          <p class="text-xl font-medium text-gray-600">能耗曲线图</p>
          <p class="text-sm text-gray-500 mt-2">（待接入 ECharts 可视化）</p>
        </div>

        <!-- Tab 3: Network Topology -->
        <div v-if="activeTab === 'topology'" class="text-center py-16">
          <div class="mb-4">
            <svg class="w-24 h-24 mx-auto text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 5a1 1 0 011-1h4a1 1 0 011 1v7a1 1 0 01-1 1H5a1 1 0 01-1-1V5zM14 5a1 1 0 011-1h4a1 1 0 011 1v7a1 1 0 01-1 1h-4a1 1 0 01-1-1V5zM4 16a1 1 0 011-1h4a1 1 0 011 1v3a1 1 0 01-1 1H5a1 1 0 01-1-1v-3zM14 16a1 1 0 011-1h4a1 1 0 011 1v3a1 1 0 01-1 1h-4a1 1 0 01-1-1v-3z"></path>
            </svg>
          </div>
          <p class="text-xl font-medium text-gray-600">拓扑变化动画</p>
          <p class="text-sm text-gray-500 mt-2">（待接入 Three.js 3D 可视化）</p>
        </div>

        <!-- Tab 4: Data Export -->
        <div v-if="activeTab === 'export'">
          <h2 class="text-2xl font-semibold mb-6" style="color: #1a1a2e;">
            数据导出
          </h2>
          <div class="grid grid-cols-1 md:grid-cols-2 gap-6 max-w-2xl mx-auto">
            <button
              @click="exportData('csv')"
              class="flex items-center justify-center gap-3 px-6 py-4 bg-blue-500 text-white font-semibold rounded-lg hover:bg-blue-600 transition-all duration-300 hover:shadow-lg"
            >
              <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"></path>
              </svg>
              导出 CSV
            </button>

            <button
              @click="exportData('json')"
              class="flex items-center justify-center gap-3 px-6 py-4 text-white font-semibold rounded-lg transition-all duration-300 hover:shadow-lg"
              style="background-color: #16a085;"
            >
              <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"></path>
              </svg>
              导出 JSON
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { simulationAPI } from '../api/simulation'

const route = useRoute()
const taskId = route.params.id

const activeTab = ref('overview')

const tabs = [
  { id: 'overview', name: '概览' },
  { id: 'energy', name: '能耗分析' },
  { id: 'topology', name: '网络拓扑' },
  { id: 'export', name: '数据导出' }
]

const result = ref({
  rounds_completed: 0,
  alive_nodes_per_round: [],
  energy_per_round: [],
  packets_delivered: 0,
  packets_dropped: 0,
  avg_delay: 0,
  fnd_round: 0,
  lnd_round: 0,
  throughput: 0
})

const packetLossRate = computed(() => {
  const total = result.value.packets_delivered + result.value.packets_dropped
  if (total === 0) return 0
  return ((result.value.packets_dropped / total) * 100).toFixed(2)
})

const fetchResult = async () => {
  try {
    const response = await simulationAPI.getResult(taskId)
    result.value = response.data
  } catch (error) {
    console.error('Failed to fetch result:', error)
  }
}

const exportData = async (format) => {
  try {
    const response = await simulationAPI.exportData(taskId, format)
    const blob = new Blob([response.data], {
      type: format === 'csv' ? 'text/csv' : 'application/json'
    })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `simulation_${taskId}.${format}`
    link.click()
    window.URL.revokeObjectURL(url)
  } catch (error) {
    console.error('Failed to export data:', error)
    alert('数据导出功能尚未实现')
  }
}

onMounted(() => {
  fetchResult()
})
</script>
