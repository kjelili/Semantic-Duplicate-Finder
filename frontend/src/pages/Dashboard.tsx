import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { apiClient, Scan } from '../lib/api'
import { Search, Play, Clock, CheckCircle, XCircle } from 'lucide-react'

export default function Dashboard() {
  const [scans, setScans] = useState<Scan[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadScans()
  }, [])

  const loadScans = async () => {
    try {
      const response = await apiClient.listScans()
      setScans(response.data)
    } catch (error) {
      console.error('Failed to load scans:', error)
    } finally {
      setLoading(false)
    }
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="w-5 h-5 text-green-400" />
      case 'running':
        return <Clock className="w-5 h-5 text-blue-400 animate-spin" />
      case 'failed':
        return <XCircle className="w-5 h-5 text-red-400" />
      default:
        return <Clock className="w-5 h-5 text-gray-400" />
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'bg-green-500/10 text-green-400 border-green-500/20'
      case 'running':
        return 'bg-blue-500/10 text-blue-400 border-blue-500/20'
      case 'failed':
        return 'bg-red-500/10 text-red-400 border-red-500/20'
      default:
        return 'bg-gray-500/10 text-gray-400 border-gray-500/20'
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-400"></div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold text-white">Dashboard</h2>
          <p className="text-slate-400 mt-1">Monitor your duplicate detection scans</p>
        </div>
        <Link
          to="/scan-config"
          className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium transition-colors flex items-center"
        >
          <Search className="w-4 h-4 mr-2" />
          New Scan
        </Link>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
          <div className="text-slate-400 text-sm font-medium">Total Scans</div>
          <div className="text-2xl font-bold text-white mt-2">{scans.length}</div>
        </div>
        <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
          <div className="text-slate-400 text-sm font-medium">Completed</div>
          <div className="text-2xl font-bold text-green-400 mt-2">
            {scans.filter(s => s.status === 'completed').length}
          </div>
        </div>
        <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
          <div className="text-slate-400 text-sm font-medium">Total Duplicates</div>
          <div className="text-2xl font-bold text-yellow-400 mt-2">
            {scans.reduce((sum, s) => sum + s.duplicates_found, 0)}
          </div>
        </div>
        <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
          <div className="text-slate-400 text-sm font-medium">Clusters Created</div>
          <div className="text-2xl font-bold text-purple-400 mt-2">
            {scans.reduce((sum, s) => sum + s.clusters_created, 0)}
          </div>
        </div>
      </div>

      {/* Scans List */}
      <div className="bg-slate-800 rounded-lg border border-slate-700">
        <div className="px-6 py-4 border-b border-slate-700">
          <h3 className="text-lg font-semibold text-white">Recent Scans</h3>
        </div>
        <div className="divide-y divide-slate-700">
          {scans.length === 0 ? (
            <div className="px-6 py-12 text-center text-slate-400">
              No scans yet. Create your first scan to get started.
            </div>
          ) : (
            scans.map((scan) => (
              <div key={scan.id} className="px-6 py-4 hover:bg-slate-700/50 transition-colors">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-4 flex-1">
                    {getStatusIcon(scan.status)}
                    <div className="flex-1">
                      <div className="flex items-center space-x-3">
                        <h4 className="text-white font-medium">{scan.name}</h4>
                        <span
                          className={`px-2 py-1 text-xs font-medium rounded border ${getStatusColor(
                            scan.status
                          )}`}
                        >
                          {scan.status}
                        </span>
                      </div>
                      <div className="flex items-center space-x-4 mt-1 text-sm text-slate-400">
                        <span>{scan.total_chunks_scanned} chunks</span>
                        <span>•</span>
                        <span>{scan.duplicates_found} duplicates</span>
                        <span>•</span>
                        <span>{scan.clusters_created} clusters</span>
                        <span>•</span>
                        <span>{new Date(scan.created_at).toLocaleString()}</span>
                      </div>
                    </div>
                  </div>
                  <div className="flex items-center space-x-2">
                    {scan.status === 'completed' && (
                      <Link
                        to={`/clusters/${scan.id}`}
                        className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-sm font-medium transition-colors"
                      >
                        Review Clusters
                      </Link>
                    )}
                    {scan.status === 'pending' && (
                      <button
                        onClick={async () => {
                          try {
                            await apiClient.startScan(scan.id)
                            loadScans()
                          } catch (error) {
                            console.error('Failed to start scan:', error)
                          }
                        }}
                        className="px-4 py-2 bg-green-600 hover:bg-green-700 text-white rounded-lg text-sm font-medium transition-colors flex items-center"
                      >
                        <Play className="w-4 h-4 mr-1" />
                        Start
                      </button>
                    )}
                  </div>
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  )
}
