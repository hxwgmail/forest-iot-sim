<template>
  <div class="min-h-screen flex flex-col items-center justify-center" style="background-color: #f0f2f5;">
    <div class="text-center px-8 max-w-4xl">
      <!-- Main Title -->
      <h1 class="text-6xl font-bold mb-4" style="color: #1a1a2e;">
        林区物联网生态监测仿真系统
      </h1>

      <!-- English Subtitle -->
      <p class="text-2xl mb-8 text-gray-600">
        Forest IoT Ecological Monitoring Simulation Platform
      </p>

      <!-- Feature Introduction -->
      <div class="text-lg text-gray-700 mb-12 space-y-3 leading-relaxed">
        <p>
          本平台提供林区无线传感网络（WSN）的全流程仿真能力，
          从数据生成、MAC 层通信竞争、多跳路由协议到数据汇聚优化。
        </p>
        <p>
          支持 LEACH、PEGASIS 等经典路由协议，CSMA/CA、TDMA 等 MAC 协议，
          以及 IGA-BACA、狮子优化算法等智能汇聚策略。
        </p>
        <p>
          通过 Three.js 3D 可视化展示林区网络拓扑，
          ECharts 实时呈现能耗、延迟、吞吐量等关键性能指标。
        </p>
      </div>

      <!-- Start Button -->
      <button
        @click="startSimulation"
        class="px-12 py-4 text-xl font-semibold text-white rounded-lg transition-all duration-300 hover:shadow-xl hover:scale-105"
        style="background-color: #16a085;"
      >
        开始仿真
      </button>

      <!-- Tech Tags -->
      <div class="mt-16 flex flex-wrap justify-center gap-4">
        <span
          v-for="tag in techTags"
          :key="tag"
          class="px-4 py-2 rounded-full text-sm font-medium"
          style="background-color: rgba(26, 26, 46, 0.1); color: #1a1a2e;"
        >
          {{ tag }}
        </span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'

const router = useRouter()

const techTags = [
  'WSN',
  'LEACH',
  'PEGASIS',
  'CSMA/CA',
  'TDMA',
  'IGA-BACA',
  'Three.js',
  'ECharts',
  'Vue 3',
  'FastAPI'
]

const startSimulation = () => {
  router.push('/config')
}
</script>

<style scoped>
button:hover {
  transform: translateY(-2px);
}
</style>
