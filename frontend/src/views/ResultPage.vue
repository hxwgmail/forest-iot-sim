<template>
  <div class="min-h-screen p-8" style="background-color: #f0f2f5;">
    <div class="max-w-7xl mx-auto">
      <h1 class="text-4xl font-bold mb-8" style="color: #1a1a2e;">
        仿真结果分析
      </h1>

      <!-- Loading State -->
      <div v-if="loading" class="bg-white rounded-lg shadow-lg p-16 text-center">
        <div class="animate-spin w-12 h-12 border-4 border-gray-200 rounded-full mx-auto mb-4" style="border-top-color: #16a085;"></div>
        <p class="text-gray-600">加载仿真结果中...</p>
      </div>

      <!-- Error State -->
      <div v-else-if="error" class="bg-white rounded-lg shadow-lg p-16 text-center">
        <svg class="w-16 h-16 mx-auto text-red-500 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"></path>
        </svg>
        <p class="text-xl font-medium text-gray-600">{{ error }}</p>
        <p class="text-sm text-gray-500 mt-2">请先运行仿真或检查任务 ID</p>
      </div>

      <!-- Result Content -->
      <template v-else>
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
                <p class="text-3xl font-bold text-blue-900">{{ fndDisplay }}</p>
                <p class="text-xs text-blue-600 mt-1">First Node Dead</p>
              </div>

              <!-- LND Round -->
              <div class="bg-gradient-to-br from-purple-50 to-purple-100 rounded-lg p-6 border-l-4 border-purple-500">
                <h3 class="text-sm font-medium text-purple-800 mb-2">LND 轮次</h3>
                <p class="text-3xl font-bold text-purple-900">{{ lndDisplay }}</p>
                <p class="text-xs text-purple-600 mt-1">Last Node Dead</p>
              </div>

              <!-- Packet Loss Rate -->
              <div class="bg-gradient-to-br from-red-50 to-red-100 rounded-lg p-6 border-l-4 border-red-500">
                <h3 class="text-sm font-medium text-red-800 mb-2">丢包率</h3>
                <p class="text-3xl font-bold text-red-900">{{ packetLossRate }}%</p>
                <p class="text-xs text-red-600 mt-1">
                  {{ result.packets_dropped.toLocaleString() }} / {{ totalPackets.toLocaleString() }}
                </p>
              </div>

              <!-- Average Delay -->
              <div class="bg-gradient-to-br from-green-50 to-green-100 rounded-lg p-6 border-l-4 border-green-500">
                <h3 class="text-sm font-medium text-green-800 mb-2">平均延迟</h3>
                <p class="text-3xl font-bold text-green-900">{{ avgDelayDisplay }}</p>
                <p class="text-xs text-green-600 mt-1">毫秒 (ms)</p>
              </div>

              <!-- Throughput -->
              <div class="bg-gradient-to-br from-yellow-50 to-yellow-100 rounded-lg p-6 border-l-4 border-yellow-500">
                <h3 class="text-sm font-medium text-yellow-800 mb-2">吞吐量</h3>
                <p class="text-3xl font-bold text-yellow-900">{{ throughputDisplay }}</p>
                <p class="text-xs text-yellow-600 mt-1">kbps</p>
              </div>

              <!-- Rounds Completed -->
              <div class="rounded-lg p-6 border-l-4" style="background: linear-gradient(to bottom right, #f0fdf4, #dcfce7); border-color: #16a085;">
                <h3 class="text-sm font-medium mb-2" style="color: #1a1a2e;">完成轮次</h3>
                <p class="text-3xl font-bold" style="color: #16a085;">{{ result.rounds_completed.toLocaleString() }}</p>
                <p class="text-xs text-gray-600 mt-1">总轮次</p>
              </div>
            </div>
          </div>

          <!-- Tab 2: Energy Analysis -->
          <div v-if="activeTab === 'energy'">
            <h2 class="text-2xl font-semibold mb-6" style="color: #1a1a2e;">
              能耗分析
            </h2>

            <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <!-- Alive Nodes Chart -->
              <div class="border rounded-lg p-4">
                <h3 class="text-lg font-medium mb-4" style="color: #1a1a2e;">存活节点数</h3>
                <v-chart
                  v-if="result.alive_nodes_per_round.length > 0"
                  :option="aliveNodesChartOption"
                  style="height: 350px;"
                  autoresize
                />
                <div v-else class="h-64 flex items-center justify-center text-gray-500">
                  暂无数据
                </div>
              </div>

              <!-- Energy Chart -->
              <div class="border rounded-lg p-4">
                <h3 class="text-lg font-medium mb-4" style="color: #1a1a2e;">剩余能量</h3>
                <v-chart
                  v-if="result.energy_per_round.length > 0"
                  :option="energyChartOption"
                  style="height: 350px;"
                  autoresize
                />
                <div v-else class="h-64 flex items-center justify-center text-gray-500">
                  暂无数据
                </div>
              </div>
            </div>
          </div>

          <!-- Tab 3: Network Topology -->
          <div v-if="activeTab === 'topology'" class="text-center py-16">
            <div class="mb-4">
              <svg class="w-24 h-24 mx-auto text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 5a1 1 0 011-1h4a1 1 0 011 1v7a1 1 0 01-1 1H5a1 1 0 01-1-1V5zM14 5a1 1 0 011-1h4a1 1 0 011 1v7a1 1 0 01-1 1h-4a1 1 0 01-1-1V5zM4 16a1 1 0 011-1h4a1 1 0 011 1v3a1 1 0 01-1 1H5a1 1 0 01-1-1v-3zM14 16a1 1 0 011-1h4a1 1 0 011 1v3a1 1 0 01-1 1h-4a1 1 0 01-1-1v-3z"></path>
              </svg>
            </div>
            <p class="text-xl font-medium text-gray-600">拓扑变化动画</p>
            <p class="text-sm text-gray-500 mt-2">(待接入 Three.js 3D 可视化)</p>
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
      </template>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { simulationAPI } from '../api/simulation'

// ECharts imports
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { LineChart } from 'echarts/charts'
import {
  GridComponent,
  TooltipComponent,
  TitleComponent,
  ToolboxComponent
} from 'echarts/components'
import VChart from 'vue-echarts'

// Register ECharts components
use([CanvasRenderer, LineChart, GridComponent, TooltipComponent, TitleComponent, ToolboxComponent])

const route = useRoute()
const taskId = route.params.id

const activeTab = ref('overview')
const loading = ref(true)
const error = ref(null)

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
  fnd_round: -1,
  lnd_round: -1,
  throughput: 0
})

// Computed values for display
const totalPackets = computed(() => {
  return result.value.packets_delivered + result.value.packets_dropped
})

const packetLossRate = computed(() => {
  if (totalPackets.value === 0) return '0.00'
  return ((result.value.packets_dropped / totalPackets.value) * 100).toFixed(1)
})

const fndDisplay = computed(() => {
  return result.value.fnd_round > 0 ? result.value.fnd_round : '--'
})

const lndDisplay = computed(() => {
  return result.value.lnd_round > 0 ? result.value.lnd_round : '--'
})

const avgDelayDisplay = computed(() => {
  return (result.value.avg_delay * 1000).toFixed(2)
})

const throughputDisplay = computed(() => {
  return (result.value.throughput / 1000).toFixed(2)
})

// ECharts options
const aliveNodesChartOption = computed(() => {
  const data = result.value.alive_nodes_per_round
  // Sample data for performance (every 10th point for large datasets)
  const sampledData = data.length > 500
    ? data.filter((_, i) => i % Math.ceil(data.length / 500) === 0 || i === data.length - 1)
    : data
  const sampledRounds = sampledData.map((_, i) =>
    Math.round(i * data.length / sampledData.length)
  )

  return {
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'axis',
      formatter: (params) => {
        const p = params[0]
        return `轮次 ${p.name}<br/>存活节点: ${p.value}`
      }
    },
    toolbox: {
      feature: {
        saveAsImage: { title: '保存图片' }
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: sampledRounds,
      name: '轮次',
      axisLine: { lineStyle: { color: '#e0e0e0' } },
      axisLabel: { color: '#666' }
    },
    yAxis: {
      type: 'value',
      name: '存活节点数',
      axisLine: { lineStyle: { color: '#e0e0e0' } },
      axisLabel: { color: '#666' },
      splitLine: { lineStyle: { color: '#e0e0e0' } }
    },
    series: [{
      data: sampledData,
      type: 'line',
      smooth: true,
      lineStyle: { color: '#16a085', width: 2 },
      areaStyle: {
        color: {
          type: 'linear',
          x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(22, 160, 133, 0.3)' },
            { offset: 1, color: 'rgba(22, 160, 133, 0.05)' }
          ]
        }
      },
      itemStyle: { color: '#16a085' }
    }]
  }
})

const energyChartOption = computed(() => {
  const data = result.value.energy_per_round
  // Sample data for performance
  const sampledData = data.length > 500
    ? data.filter((_, i) => i % Math.ceil(data.length / 500) === 0 || i === data.length - 1)
    : data
  const sampledRounds = sampledData.map((_, i) =>
    Math.round(i * data.length / sampledData.length)
  )

  return {
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'axis',
      formatter: (params) => {
        const p = params[0]
        return `轮次 ${p.name}<br/>剩余能量: ${p.value.toFixed(4)} J`
      }
    },
    toolbox: {
      feature: {
        saveAsImage: { title: '保存图片' }
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: sampledRounds,
      name: '轮次',
      axisLine: { lineStyle: { color: '#e0e0e0' } },
      axisLabel: { color: '#666' }
    },
    yAxis: {
      type: 'value',
      name: '剩余能量 (J)',
      axisLine: { lineStyle: { color: '#e0e0e0' } },
      axisLabel: { color: '#666' },
      splitLine: { lineStyle: { color: '#e0e0e0' } }
    },
    series: [{
      data: sampledData,
      type: 'line',
      smooth: true,
      lineStyle: { color: '#3498db', width: 2 },
      areaStyle: {
        color: {
          type: 'linear',
          x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(52, 152, 219, 0.3)' },
            { offset: 1, color: 'rgba(52, 152, 219, 0.05)' }
          ]
        }
      },
      itemStyle: { color: '#3498db' }
    }]
  }
})

const fetchResult = async () => {
  if (!taskId) {
    error.value = '未指定任务 ID'
    loading.value = false
    return
  }

  try {
    loading.value = true
    error.value = null
    const response = await simulationAPI.getResult(taskId)
    result.value = response.data
  } catch (err) {
    console.error('Failed to fetch result:', err)
    if (err.response?.status === 404) {
      error.value = '任务不存在'
    } else if (err.response?.status === 400) {
      error.value = '仿真尚未完成'
    } else {
      error.value = '获取结果失败'
    }
  } finally {
    loading.value = false
  }
}

const exportData = async (format) => {
  try {
    // For now, export the current result as JSON or CSV
    const data = result.value
    let content, type, filename

    if (format === 'json') {
      content = JSON.stringify(data, null, 2)
      type = 'application/json'
      filename = `simulation_${taskId || 'result'}.json`
    } else {
      // CSV format
      const rows = [
        ['Round', 'Alive Nodes', 'Energy'],
        ...data.alive_nodes_per_round.map((alive, i) => [
          i + 1,
          alive,
          data.energy_per_round[i]?.toFixed(4) || 0
        ])
      ]
      content = rows.map(r => r.join(',')).join('\n')
      type = 'text/csv'
      filename = `simulation_${taskId || 'result'}.csv`
    }

    const blob = new Blob([content], { type })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = filename
    link.click()
    window.URL.revokeObjectURL(url)
  } catch (err) {
    console.error('Failed to export data:', err)
    alert('导出失败')
  }
}

onMounted(() => {
  fetchResult()
})
</script>
