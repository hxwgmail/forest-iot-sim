<template>
  <div class="min-h-screen p-8" style="background-color: #f0f2f5;">
    <div class="max-w-7xl mx-auto">
      <h1 class="text-4xl font-bold mb-8" style="color: #1a1a2e;">
        仿真参数配置
      </h1>

      <div class="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <!-- Left Panel: Configuration Form -->
        <div class="bg-white rounded-lg shadow-lg p-8">
          <h2 class="text-2xl font-semibold mb-6" style="color: #1a1a2e;">
            网络参数
          </h2>

          <form @submit.prevent="createAndStart" class="space-y-6">
            <!-- Area Size -->
            <div class="grid grid-cols-2 gap-4">
              <div>
                <label class="block text-sm font-medium text-gray-700 mb-2">
                  区域宽度 (m)
                </label>
                <input
                  v-model.number="config.area_width"
                  type="number"
                  min="50"
                  max="500"
                  class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-offset-0"
                  :style="{ 'focus:ring-color': '#16a085' }"
                />
              </div>
              <div>
                <label class="block text-sm font-medium text-gray-700 mb-2">
                  区域高度 (m)
                </label>
                <input
                  v-model.number="config.area_height"
                  type="number"
                  min="50"
                  max="500"
                  class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2"
                  :style="{ 'focus:ring-color': '#16a085' }"
                />
              </div>
            </div>

            <!-- Number of Sensors -->
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-2">
                传感器数量: {{ config.num_sensors }}
              </label>
              <input
                v-model.number="config.num_sensors"
                type="range"
                min="10"
                max="500"
                step="10"
                class="w-full h-2 rounded-lg appearance-none cursor-pointer"
                style="background: linear-gradient(to right, #16a085 0%, #16a085 var(--value), #e5e7eb var(--value), #e5e7eb 100%);"
                :style="{ '--value': ((config.num_sensors - 10) / 490 * 100) + '%' }"
              />
            </div>

            <!-- UAV and UGV -->
            <div class="grid grid-cols-2 gap-4">
              <div>
                <label class="block text-sm font-medium text-gray-700 mb-2">
                  无人机数量
                </label>
                <input
                  v-model.number="config.num_uav"
                  type="number"
                  min="0"
                  max="5"
                  class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2"
                  :style="{ 'focus:ring-color': '#16a085' }"
                />
              </div>
              <div>
                <label class="block text-sm font-medium text-gray-700 mb-2">
                  无人车数量
                </label>
                <input
                  v-model.number="config.num_ugv"
                  type="number"
                  min="0"
                  max="3"
                  class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2"
                  :style="{ 'focus:ring-color': '#16a085' }"
                />
              </div>
            </div>

            <!-- Initial Energy -->
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-2">
                初始能量 (J): {{ config.initial_energy }}
              </label>
              <input
                v-model.number="config.initial_energy"
                type="range"
                min="0.1"
                max="2.0"
                step="0.1"
                class="w-full h-2 rounded-lg appearance-none cursor-pointer"
                style="background: linear-gradient(to right, #16a085 0%, #16a085 var(--value), #e5e7eb var(--value), #e5e7eb 100%);"
                :style="{ '--value': ((config.initial_energy - 0.1) / 1.9 * 100) + '%' }"
              />
            </div>

            <!-- MAC Protocol -->
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-2">
                MAC 协议
              </label>
              <select
                v-model="config.mac_protocol"
                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2"
                :style="{ 'focus:ring-color': '#16a085' }"
              >
                <option value="csma_ca">CSMA/CA</option>
                <option value="tdma">TDMA</option>
              </select>
            </div>

            <!-- Routing Protocol -->
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-2">
                路由协议
              </label>
              <select
                v-model="config.routing_protocol"
                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2"
                :style="{ 'focus:ring-color': '#16a085' }"
              >
                <option value="leach">LEACH</option>
                <option value="pegasis">PEGASIS</option>
                <option value="min_energy">最小能耗路由</option>
              </select>
            </div>

            <!-- Max Rounds -->
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-2">
                最大轮次
              </label>
              <input
                v-model.number="config.max_rounds"
                type="number"
                min="100"
                max="5000"
                step="100"
                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2"
                :style="{ 'focus:ring-color': '#16a085' }"
              />
            </div>

            <!-- Submit Button -->
            <button
              type="submit"
              :disabled="loading"
              class="w-full py-3 text-white font-semibold rounded-lg transition-all duration-300 hover:shadow-lg disabled:opacity-50 disabled:cursor-not-allowed"
              style="background-color: #16a085;"
            >
              {{ loading ? '创建中...' : '创建并启动仿真' }}
            </button>
          </form>
        </div>

        <!-- Right Panel: Preview -->
        <div class="bg-white rounded-lg shadow-lg p-8 flex items-center justify-center">
          <div class="text-center text-gray-500">
            <div class="mb-4">
              <svg class="w-24 h-24 mx-auto text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 20l-5.447-2.724A1 1 0 013 16.382V5.618a1 1 0 011.447-.894L9 7m0 13l6-3m-6 3V7m6 10l4.553 2.276A1 1 0 0021 18.382V7.618a1 1 0 00-.553-.894L15 4m0 13V4m0 0L9 7"></path>
              </svg>
            </div>
            <p class="text-lg font-medium">节点分布预览</p>
            <p class="text-sm mt-2">（待接入 Three.js 3D 可视化）</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { simulationAPI } from '../api/simulation'

const router = useRouter()
const loading = ref(false)

const config = ref({
  area_width: 200,
  area_height: 200,
  num_sensors: 100,
  num_uav: 0,
  num_ugv: 0,
  sink_position: { x: 100, y: 100, z: 0 },
  initial_energy: 0.5,
  mac_protocol: 'csma_ca',
  routing_protocol: 'leach',
  max_rounds: 2000,
  packet_size: 4000
})

const createAndStart = async () => {
  loading.value = true
  try {
    // Create simulation
    const createResp = await simulationAPI.createSimulation(config.value)
    const taskId = createResp.data.task_id

    // Start simulation
    await simulationAPI.startSimulation(taskId)

    // Navigate to run page
    router.push(`/run/${taskId}`)
  } catch (error) {
    console.error('Failed to create simulation:', error)
    alert('创建仿真失败，请检查后端服务是否运行')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
input[type="range"]::-webkit-slider-thumb {
  appearance: none;
  width: 20px;
  height: 20px;
  background: #16a085;
  cursor: pointer;
  border-radius: 50%;
}

input[type="range"]::-moz-range-thumb {
  width: 20px;
  height: 20px;
  background: #16a085;
  cursor: pointer;
  border-radius: 50%;
  border: none;
}
</style>
