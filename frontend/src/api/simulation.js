import axios from 'axios'

const api = axios.create({
  baseURL: 'http://localhost:8000/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

export const simulationAPI = {
  /**
   * Create a new simulation task
   * @param {Object} config - Simulation configuration
   * @returns {Promise<{task_id: string, status: string}>}
   */
  createSimulation(config) {
    return api.post('/simulation/create', config)
  },

  /**
   * Start a simulation task
   * @param {string} id - Task ID
   * @returns {Promise<{task_id: string, status: string}>}
   */
  startSimulation(id) {
    return api.post(`/simulation/${id}/start`)
  },

  /**
   * Get simulation status
   * @param {string} id - Task ID
   * @returns {Promise<{task_id: string, status: string}>}
   */
  getStatus(id) {
    return api.get(`/simulation/${id}/status`)
  },

  /**
   * Get simulation result
   * @param {string} id - Task ID
   * @returns {Promise<Object>} Simulation result
   */
  getResult(id) {
    return api.get(`/simulation/${id}/result`)
  },

  /**
   * Get network topology
   * @param {string} id - Task ID
   * @returns {Promise<Object>} Topology data
   */
  getTopology(id) {
    return api.get(`/simulation/${id}/topology`)
  },

  /**
   * Export simulation data
   * @param {string} id - Task ID
   * @param {string} format - Export format ('csv' or 'json')
   * @returns {Promise<Blob>} File data
   */
  exportData(id, format = 'csv') {
    return api.get(`/data/export/${id}`, {
      params: { format },
      responseType: 'blob'
    })
  }
}

/**
 * Compare multiple protocol combinations
 * @param {Object} params - Comparison parameters
 * @param {Array} params.configs - Array of {mac_protocol, routing_protocol}
 * @param {number} params.num_sensors - Number of sensors
 * @param {number} params.area_width - Area width
 * @param {number} params.area_height - Area height
 * @param {number} params.initial_energy - Initial energy
 * @param {number} params.max_rounds - Maximum rounds
 * @param {number} params.seed - Random seed
 * @returns {Promise<{experiments: Array}>} Comparison results
 */
export async function compareProtocols(params) {
  const response = await api.post('/analysis/compare', params, {
    timeout: 120000  // Extended timeout for multi-simulation comparison
  })
  return response.data
}

export default simulationAPI
