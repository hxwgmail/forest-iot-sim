import { createRouter, createWebHistory } from 'vue-router'
import HomePage from '../views/HomePage.vue'
import SimConfigPage from '../views/SimConfigPage.vue'
import SimRunPage from '../views/SimRunPage.vue'
import ResultPage from '../views/ResultPage.vue'
import ComparePage from '../views/ComparePage.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: HomePage
  },
  {
    path: '/config',
    name: 'SimConfig',
    component: SimConfigPage
  },
  {
    path: '/run/:id',
    name: 'SimRun',
    component: SimRunPage
  },
  {
    path: '/result/:id',
    name: 'Result',
    component: ResultPage
  },
  {
    path: '/compare',
    name: 'Compare',
    component: ComparePage
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
