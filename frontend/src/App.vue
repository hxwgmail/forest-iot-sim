<template>
  <div id="app">
    <!-- Top Navigation Bar -->
    <nav class="shadow-md" style="background-color: #1a1a2e;">
      <div class="max-w-7xl mx-auto px-8 py-4">
        <div class="flex justify-between items-center">
          <!-- Logo / Project Name -->
          <div class="text-white text-xl font-bold">
            Forest IoT Sim
          </div>

          <!-- Navigation Links -->
          <div class="flex gap-6">
            <router-link
              to="/"
              class="text-white hover:text-gray-300 transition-colors duration-200 px-3 py-2"
              :class="{ 'active-link': $route.path === '/' }"
            >
              首页
            </router-link>
            <router-link
              to="/config"
              class="text-white hover:text-gray-300 transition-colors duration-200 px-3 py-2"
              :class="{ 'active-link': $route.path === '/config' }"
            >
              仿真配置
            </router-link>
            <router-link
              to="/compare"
              class="text-white hover:text-gray-300 transition-colors duration-200 px-3 py-2"
              :class="{ 'active-link': $route.path === '/compare' }"
            >
              协议对比
            </router-link>
            <a
              href="http://localhost:8000/docs"
              target="_blank"
              class="text-white hover:text-gray-300 transition-colors duration-200 px-3 py-2"
            >
              API 文档 ↗
            </a>
          </div>
        </div>
      </div>
    </nav>

    <!-- Main Content -->
    <router-view />
  </div>
</template>

<script setup>
</script>

<style scoped>
.active-link {
  border-bottom: 3px solid #16a085;
  padding-bottom: 1px;
}

a {
  text-decoration: none;
}
</style>
