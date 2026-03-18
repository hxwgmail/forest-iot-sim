<template>
  <div class="min-h-screen p-8" style="background-color: #f0f2f5;">
    <div class="max-w-7xl mx-auto">
      <h1 class="text-4xl font-bold mb-8" style="color: #1a1a2e;">
        协议对比分析
      </h1>

      <!-- Configuration Panel -->
      <div class="bg-white rounded-lg shadow-lg p-6 mb-8">
        <h2 class="text-xl font-semibold mb-4" style="color: #1a1a2e;">选择协议组合</h2>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
          <!-- MAC Protocol Selection -->
          <div>
            <h3 class="text-sm font-medium text-gray-700 mb-2">MAC 协议</h3>
            <div class="space-y-2">
              <label class="flex items-center">
                <input type="checkbox" v-model="selectedMACs" value="csma_ca" class="mr-2 h-4 w-4">
                <span>CSMA/CA</span>
              </label>
              <label class="flex items-center">
                <input type="checkbox" v-model="selectedMACs" value="tdma" class="mr-2 h-4 w-4">
                <span>TDMA</span>
              </label>
            </div>
          </div>

          <!-- Routing Protocol Selection -->
          <div>
            <h3 class="text-sm font-medium text-gray-700 mb-2">路由协议</h3>
            <div class="space-y-2">
              <label class="flex items-center">
                <input type="checkbox" v-model="selectedRoutings" value="leach" class="mr-2 h-4 w-4">
                <span>LEACH</span>
              </label>
              <label class="flex items-center">
                <input type="checkbox" v-model="selectedRoutings" value="pegasis" class="mr-2 h-4 w-4">
                <span>PEGASIS</span>
              </label>
              <label class="flex items-center">
                <input type="checkbox" v-model="selectedRoutings" value="min_energy" class="mr-2 h-4 w-4">
                <span>最小能耗路由</span>
              </label>
            </div>
          </div>
        </div>

        <!-- Shared Parameters -->
        <div class="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">节点数</label>
            <input type="number" v-model.number="params.numSensors" min="10" max="500"
              class="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2"
              style="--tw-ring-color: #16a085;"
            >
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">初始能量 (J)</label>
            <input type="number" v-model.number="params.initialEnergy" min="0.1" max="10" step="0.1"
              class="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2"
            >
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">最大轮次</label>
            <input type="number" v-model.number="params.maxRounds" min="100" max="2000"
              class="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2"
            >
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">区域大小 (m)</label>
            <input type="number" v-model.number="params.areaSize" min="50" max="500"
              class="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2"
            >
          </div>
        </div>

        <!-- Run Button -->
        <div class="flex justify-center">
          <button
            @click="runComparison"
            :disabled="loading || selectedConfigs.length === 0"
            class="px-8 py-3 text-white font-semibold rounded-lg transition-all duration-300 hover:shadow-lg disabled:opacity-50 disabled:cursor-not-allowed"
            style="background-color: #16a085;"
          >
            <span v-if="loading" class="flex items-center gap-2">
              <svg class="animate-spin h-5 w-5" fill="none" viewBox="0 0 24 24">
                <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
              运行仿真中...
            </span>
            <span v-else>运行对比 ({{ selectedConfigs.length }} 种组合)</span>
          </button>
        </div>
      </div>

      <!-- Results Section -->
      <div v-if="results.length > 0" class="space-y-8">
        <!-- Summary Table -->
        <div class="bg-white rounded-lg shadow-lg p-6">
          <h2 class="text-xl font-semibold mb-4" style="color: #1a1a2e;">对比结果</h2>
          <div class="overflow-x-auto">
            <table class="w-full text-sm">
              <thead>
                <tr class="border-b" style="background-color: #f8f9fa;">
                  <th class="py-3 px-4 text-left font-semibold">MAC</th>
                  <th class="py-3 px-4 text-left font-semibold">路由</th>
                  <th class="py-3 px-4 text-right font-semibold">FND</th>
                  <th class="py-3 px-4 text-right font-semibold">LND</th>
                  <th class="py-3 px-4 text-right font-semibold">丢包率</th>
                  <th class="py-3 px-4 text-right font-semibold">吞吐量</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(exp, idx) in results" :key="idx" class="border-b hover:bg-gray-50">
                  <td class="py-3 px-4">{{ exp.mac.toUpperCase() }}</td>
                  <td class="py-3 px-4">{{ routingLabels[exp.routing] }}</td>
                  <td class="py-3 px-4 text-right font-mono" :class="{ 'text-green-600 font-bold': exp.fnd === maxFND }">
                    {{ exp.fnd }}
                  </td>
                  <td class="py-3 px-4 text-right font-mono">{{ exp.lnd }}</td>
                  <td class="py-3 px-4 text-right font-mono">{{ (exp.loss_rate * 100).toFixed(1) }}%</td>
                  <td class="py-3 px-4 text-right font-mono">{{ (exp.throughput / 1000).toFixed(2) }} kbps</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <!-- FND/LND Bar Chart -->
        <div class="bg-white rounded-lg shadow-lg p-6">
          <h2 class="text-xl font-semibold mb-4" style="color: #1a1a2e;">FND/LND 对比</h2>
          <v-chart :option="fndLndChartOption" style="height: 300px;" autoresize />
        </div>

        <!-- Alive Nodes Comparison Chart -->
        <div class="bg-white rounded-lg shadow-lg p-6">
          <h2 class="text-xl font-semibold mb-4" style="color: #1a1a2e;">存活节点对比</h2>
          <v-chart :option="aliveCompareChartOption" style="height: 400px;" autoresize />
        </div>

        <!-- Energy Comparison Chart -->
        <div class="bg-white rounded-lg shadow-lg p-6">
          <h2 class="text-xl font-semibold mb-4" style="color: #1a1a2e;">能量消耗对比</h2>
          <v-chart :option="energyCompareChartOption" style="height: 400px;" autoresize />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { compareProtocols } from '../api/simulation'

// ECharts imports
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { LineChart, BarChart } from 'echarts/charts'
import {
  GridComponent,
  TooltipComponent,
  LegendComponent,
  TitleComponent,
  ToolboxComponent
} from 'echarts/components'
import VChart from 'vue-echarts'

// Register ECharts components
use([CanvasRenderer, LineChart, BarChart, GridComponent, TooltipComponent, LegendComponent, TitleComponent, ToolboxComponent])

// Protocol colors
const protocolColors = {
  'csma_ca-leach': '#16a085',
  'csma_ca-pegasis': '#e74c3c',
  'csma_ca-min_energy': '#3498db',
  'tdma-leach': '#2ecc71',
  'tdma-pegasis': '#e67e22',
  'tdma-min_energy': '#9b59b6'
}

const routingLabels = {
  leach: 'LEACH',
  pegasis: 'PEGASIS',
  min_energy: '最小能耗'
}

// Form state
const selectedMACs = ref(['csma_ca', 'tdma'])
const selectedRoutings = ref(['leach', 'pegasis', 'min_energy'])
const params = ref({
  numSensors: 100,
  initialEnergy: 0.5,
  maxRounds: 500,
  areaSize: 200
})

const loading = ref(false)
const results = ref([])

// Computed: selected protocol combinations
const selectedConfigs = computed(() => {
  const configs = []
  for (const mac of selectedMACs.value) {
    for (const routing of selectedRoutings.value) {
      configs.push({ mac_protocol: mac, routing_protocol: routing })
    }
  }
  return configs
})

// Computed: max FND for highlighting
const maxFND = computed(() => {
  if (results.value.length === 0) return 0
  return Math.max(...results.value.map(r => r.fnd))
})

// Run comparison
const runComparison = async () => {
  if (selectedConfigs.value.length === 0) {
    alert('请至少选择一种 MAC 和路由协议组合')
    return
  }

  loading.value = true
  results.value = []

  try {
    const response = await compareProtocols({
      configs: selectedConfigs.value,
      num_sensors: params.value.numSensors,
      area_width: params.value.areaSize,
      area_height: params.value.areaSize,
      initial_energy: params.value.initialEnergy,
      max_rounds: params.value.maxRounds,
      seed: 42
    })
    results.value = response.experiments
  } catch (err) {
    console.error('Comparison failed:', err)
    alert('对比实验失败: ' + (err.response?.data?.detail || err.message))
  } finally {
    loading.value = false
  }
}

// Chart: FND/LND bar comparison
const fndLndChartOption = computed(() => {
  const labels = results.value.map(r => `${r.mac.toUpperCase()}\n${routingLabels[r.routing]}`)

  return {
    backgroundColor: 'transparent',
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    legend: { data: ['FND', 'LND'] },
    toolbox: { feature: { saveAsImage: { title: '保存图片' } } },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: {
      type: 'category',
      data: labels,
      axisLabel: { interval: 0, rotate: 0 }
    },
    yAxis: { type: 'value', name: '轮次' },
    series: [
      {
        name: 'FND',
        type: 'bar',
        data: results.value.map(r => r.fnd),
        itemStyle: { color: '#16a085' }
      },
      {
        name: 'LND',
        type: 'bar',
        data: results.value.map(r => r.lnd),
        itemStyle: { color: '#3498db' }
      }
    ]
  }
})

// Chart: Alive nodes comparison
const aliveCompareChartOption = computed(() => {
  const series = results.value.map(exp => {
    const colorKey = `${exp.mac}-${exp.routing}`
    const data = exp.alive_per_round

    // Sample for performance
    const sampledData = data.length > 300
      ? data.filter((_, i) => i % Math.ceil(data.length / 300) === 0 || i === data.length - 1)
      : data

    return {
      name: `${exp.mac.toUpperCase()} + ${routingLabels[exp.routing]}`,
      type: 'line',
      smooth: true,
      data: sampledData,
      lineStyle: { color: protocolColors[colorKey], width: 2 },
      itemStyle: { color: protocolColors[colorKey] },
      showSymbol: false
    }
  })

  // Generate x-axis labels based on max rounds
  const maxLen = Math.max(...results.value.map(r => r.alive_per_round.length))
  const sampleRate = maxLen > 300 ? Math.ceil(maxLen / 300) : 1
  const xData = Array.from(
    { length: Math.ceil(maxLen / sampleRate) },
    (_, i) => i * sampleRate
  )

  return {
    backgroundColor: 'transparent',
    tooltip: { trigger: 'axis' },
    legend: { type: 'scroll', bottom: 0 },
    toolbox: { feature: { saveAsImage: { title: '保存图片' } } },
    grid: { left: '3%', right: '4%', bottom: '15%', containLabel: true },
    xAxis: {
      type: 'category',
      data: xData,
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
    series
  }
})

// Chart: Energy comparison
const energyCompareChartOption = computed(() => {
  const series = results.value.map(exp => {
    const colorKey = `${exp.mac}-${exp.routing}`
    const data = exp.energy_per_round

    // Sample for performance
    const sampledData = data.length > 300
      ? data.filter((_, i) => i % Math.ceil(data.length / 300) === 0 || i === data.length - 1)
      : data

    return {
      name: `${exp.mac.toUpperCase()} + ${routingLabels[exp.routing]}`,
      type: 'line',
      smooth: true,
      data: sampledData,
      lineStyle: { color: protocolColors[colorKey], width: 2 },
      itemStyle: { color: protocolColors[colorKey] },
      showSymbol: false
    }
  })

  const maxLen = Math.max(...results.value.map(r => r.energy_per_round.length))
  const sampleRate = maxLen > 300 ? Math.ceil(maxLen / 300) : 1
  const xData = Array.from(
    { length: Math.ceil(maxLen / sampleRate) },
    (_, i) => i * sampleRate
  )

  return {
    backgroundColor: 'transparent',
    tooltip: { trigger: 'axis' },
    legend: { type: 'scroll', bottom: 0 },
    toolbox: { feature: { saveAsImage: { title: '保存图片' } } },
    grid: { left: '3%', right: '4%', bottom: '15%', containLabel: true },
    xAxis: {
      type: 'category',
      data: xData,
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
    series
  }
})
</script>
