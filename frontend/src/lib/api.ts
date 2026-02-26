import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
})

export interface ConnectorConfig {
  type: string
  config: Record<string, any>
}

export interface ScanConfig {
  embedding_threshold: number
  verifier_threshold: number
  max_neighbors: number
  numeric_conflict_protection: boolean
  blocking_rules?: Record<string, any>
}

export interface ScanCreate {
  name: string
  connector_config: ConnectorConfig
  scan_config: ScanConfig
}

export interface Scan {
  id: number
  name: string
  status: string
  total_chunks_scanned: number
  duplicates_found: number
  clusters_created: number
  created_at: string
}

export interface Cluster {
  id: number
  cluster_id: string
  confidence: number
  size: number
  canonical_chunk_id?: string
  canonical_mode: string
  status: string
  members: Array<{
    chunk_id: string
    chunk_text: string
    similarity_score: number
    verifier_score?: number
    metadata?: Record<string, any>
  }>
  created_at: string
}

export const apiClient = {
  // Health
  health: () => api.get('/health'),

  // Connectors
  getConnectorTypes: () => api.get('/connectors/types'),
  testConnector: (config: ConnectorConfig) =>
    api.post('/connectors/test', config),

  // Scans
  createScan: (scan: ScanCreate) => api.post('/scans', scan),
  listScans: () => api.get('/scans'),
  getScan: (id: number) => api.get(`/scans/${id}`),
  startScan: (id: number) => api.post(`/scans/${id}/start`),

  // Clusters
  listClusters: (runId: number) => api.get(`/clusters/run/${runId}`),
  getCluster: (id: number) => api.get(`/clusters/${id}`),
  updateCluster: (id: number, data: { status: string; canonical_mode?: string }) =>
    api.patch(`/clusters/${id}`, data),
}
