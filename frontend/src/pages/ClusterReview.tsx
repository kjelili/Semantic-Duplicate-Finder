import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { ArrowLeft, Check, X, ChevronDown, ChevronUp } from 'lucide-react'
import { apiClient, Cluster } from '../lib/api'

export default function ClusterReview() {
  const { runId } = useParams<{ runId: string }>()
  const [clusters, setClusters] = useState<Cluster[]>([])
  const [loading, setLoading] = useState(true)
  const [expandedCluster, setExpandedCluster] = useState<number | null>(null)

  useEffect(() => {
    if (runId) {
      loadClusters(parseInt(runId))
    }
  }, [runId])

  const loadClusters = async (id: number) => {
    try {
      const response = await apiClient.listClusters(id)
      setClusters(response.data)
    } catch (error) {
      console.error('Failed to load clusters:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleUpdateStatus = async (clusterId: number, status: string) => {
    try {
      await apiClient.updateCluster(clusterId, { status })
      if (runId) {
        loadClusters(parseInt(runId))
      }
    } catch (error) {
      console.error('Failed to update cluster:', error)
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
      <div className="flex items-center space-x-4">
        <Link
          to="/"
          className="p-2 hover:bg-slate-700 rounded-lg transition-colors"
        >
          <ArrowLeft className="w-5 h-5 text-slate-400" />
        </Link>
        <div>
          <h2 className="text-3xl font-bold text-white">Cluster Review</h2>
          <p className="text-slate-400 mt-1">Review and manage duplicate clusters</p>
        </div>
      </div>

      <div className="bg-slate-800 rounded-lg border border-slate-700">
        <div className="px-6 py-4 border-b border-slate-700">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-semibold text-white">
              {clusters.length} Clusters Found
            </h3>
            <div className="text-sm text-slate-400">
              {clusters.filter((c) => c.status === 'approved').length} approved,{' '}
              {clusters.filter((c) => c.status === 'skipped').length} skipped
            </div>
          </div>
        </div>

        <div className="divide-y divide-slate-700">
          {clusters.length === 0 ? (
            <div className="px-6 py-12 text-center text-slate-400">
              No clusters found for this scan.
            </div>
          ) : (
            clusters.map((cluster) => (
              <div key={cluster.id} className="px-6 py-4">
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center space-x-3 mb-2">
                      <span className="text-sm font-medium text-blue-400">
                        Cluster {cluster.cluster_id.slice(0, 8)}
                      </span>
                      <span
                        className={`px-2 py-1 text-xs font-medium rounded ${
                          cluster.status === 'approved'
                            ? 'bg-green-500/10 text-green-400 border border-green-500/20'
                            : cluster.status === 'skipped'
                            ? 'bg-gray-500/10 text-gray-400 border border-gray-500/20'
                            : 'bg-yellow-500/10 text-yellow-400 border border-yellow-500/20'
                        }`}
                      >
                        {cluster.status || 'pending'}
                      </span>
                      <span className="text-sm text-slate-400">
                        {cluster.size} chunks • {(cluster.confidence * 100).toFixed(1)}% confidence
                      </span>
                    </div>

                    {expandedCluster === cluster.id ? (
                      <div className="mt-4 space-y-4">
                        {cluster.members.map((member, idx) => (
                          <div
                            key={member.chunk_id}
                            className="bg-slate-700/50 rounded-lg p-4 border border-slate-600"
                          >
                            <div className="flex items-start justify-between mb-2">
                              <span className="text-sm font-medium text-slate-300">
                                Chunk {idx + 1} ({member.chunk_id.slice(0, 8)})
                              </span>
                              <div className="text-xs text-slate-400 space-x-2">
                                <span>
                                  Sim: {(member.similarity_score * 100).toFixed(1)}%
                                </span>
                                {member.verifier_score && (
                                  <span>
                                    Verifier: {(member.verifier_score * 100).toFixed(1)}%
                                  </span>
                                )}
                              </div>
                            </div>
                            <p className="text-sm text-slate-300 leading-relaxed">
                              {member.chunk_text.slice(0, 500)}
                              {member.chunk_text.length > 500 && '...'}
                            </p>
                          </div>
                        ))}
                        <button
                          onClick={() => setExpandedCluster(null)}
                          className="text-sm text-blue-400 hover:text-blue-300 flex items-center"
                        >
                          <ChevronUp className="w-4 h-4 mr-1" />
                          Collapse
                        </button>
                      </div>
                    ) : (
                      <div className="mt-2">
                        <p className="text-sm text-slate-400 line-clamp-2">
                          {cluster.members[0]?.chunk_text.slice(0, 200)}
                          {cluster.members[0]?.chunk_text.length > 200 && '...'}
                        </p>
                        <button
                          onClick={() => setExpandedCluster(cluster.id)}
                          className="text-sm text-blue-400 hover:text-blue-300 mt-2 flex items-center"
                        >
                          <ChevronDown className="w-4 h-4 mr-1" />
                          Show all {cluster.size} chunks
                        </button>
                      </div>
                    )}
                  </div>

                  {cluster.status !== 'approved' && cluster.status !== 'skipped' && (
                    <div className="flex items-center space-x-2 ml-4">
                      <button
                        onClick={() => handleUpdateStatus(cluster.id, 'approved')}
                        className="p-2 bg-green-600/20 hover:bg-green-600/30 text-green-400 rounded-lg transition-colors"
                        title="Approve"
                      >
                        <Check className="w-5 h-5" />
                      </button>
                      <button
                        onClick={() => handleUpdateStatus(cluster.id, 'skipped')}
                        className="p-2 bg-red-600/20 hover:bg-red-600/30 text-red-400 rounded-lg transition-colors"
                        title="Skip"
                      >
                        <X className="w-5 h-5" />
                      </button>
                    </div>
                  )}
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  )
}
