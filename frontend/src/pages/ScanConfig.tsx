import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Save, ArrowLeft } from 'lucide-react'
import { apiClient, ScanCreate } from '../lib/api'
import { Link } from 'react-router-dom'

export default function ScanConfig() {
  const navigate = useNavigate()
  const [loading, setLoading] = useState(false)
  const [formData, setFormData] = useState<ScanCreate>({
    name: '',
    connector_config: {
      type: 'qdrant',
      config: {
        url: 'http://localhost:6333',
        api_key: '',
        collection_name: 'default',
      },
    },
    scan_config: {
      embedding_threshold: 0.92,
      verifier_threshold: 0.85,
      max_neighbors: 50,
      numeric_conflict_protection: true,
    },
  })

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)

    try {
      await apiClient.createScan(formData)
      navigate('/')
    } catch (error) {
      console.error('Failed to create scan:', error)
      alert('Failed to create scan. Please check your configuration.')
    } finally {
      setLoading(false)
    }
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
          <h2 className="text-3xl font-bold text-white">New Scan Configuration</h2>
          <p className="text-slate-400 mt-1">Configure a new duplicate detection scan</p>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Basic Info */}
        <div className="bg-slate-800 rounded-lg border border-slate-700 p-6">
          <h3 className="text-lg font-semibold text-white mb-4">Basic Information</h3>
          <div>
            <label className="block text-sm font-medium text-slate-300 mb-2">
              Scan Name
            </label>
            <input
              type="text"
              value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              required
              className="w-full px-3 py-2 bg-slate-700 border border-slate-600 rounded-lg text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="My Duplicate Detection Scan"
            />
          </div>
        </div>

        {/* Connector Config */}
        <div className="bg-slate-800 rounded-lg border border-slate-700 p-6">
          <h3 className="text-lg font-semibold text-white mb-4">Connector Configuration</h3>
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-slate-300 mb-2">
                Connector Type
              </label>
              <select
                value={formData.connector_config.type}
                onChange={(e) =>
                  setFormData({
                    ...formData,
                    connector_config: {
                      ...formData.connector_config,
                      type: e.target.value,
                    },
                  })
                }
                className="w-full px-3 py-2 bg-slate-700 border border-slate-600 rounded-lg text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="qdrant">Qdrant</option>
                <option value="pgvector">PostgreSQL (pgvector)</option>
              </select>
            </div>

            {Object.keys(formData.connector_config.config).map((key) => (
              <div key={key}>
                <label className="block text-sm font-medium text-slate-300 mb-2">
                  {key.replace('_', ' ').replace(/\b\w/g, (l) => l.toUpperCase())}
                </label>
                <input
                  type={key.includes('password') || key.includes('api_key') ? 'password' : 'text'}
                  value={formData.connector_config.config[key] || ''}
                  onChange={(e) =>
                    setFormData({
                      ...formData,
                      connector_config: {
                        ...formData.connector_config,
                        config: {
                          ...formData.connector_config.config,
                          [key]: e.target.value,
                        },
                      },
                    })
                  }
                  className="w-full px-3 py-2 bg-slate-700 border border-slate-600 rounded-lg text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
            ))}
          </div>
        </div>

        {/* Scan Config */}
        <div className="bg-slate-800 rounded-lg border border-slate-700 p-6">
          <h3 className="text-lg font-semibold text-white mb-4">Scan Parameters</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-slate-300 mb-2">
                Embedding Threshold ({formData.scan_config.embedding_threshold})
              </label>
              <input
                type="range"
                min="0.5"
                max="1.0"
                step="0.01"
                value={formData.scan_config.embedding_threshold}
                onChange={(e) =>
                  setFormData({
                    ...formData,
                    scan_config: {
                      ...formData.scan_config,
                      embedding_threshold: parseFloat(e.target.value),
                    },
                  })
                }
                className="w-full"
              />
              <p className="text-xs text-slate-400 mt-1">
                Minimum embedding similarity to consider (0.5-1.0)
              </p>
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-300 mb-2">
                Verifier Threshold ({formData.scan_config.verifier_threshold})
              </label>
              <input
                type="range"
                min="0.5"
                max="1.0"
                step="0.01"
                value={formData.scan_config.verifier_threshold}
                onChange={(e) =>
                  setFormData({
                    ...formData,
                    scan_config: {
                      ...formData.scan_config,
                      verifier_threshold: parseFloat(e.target.value),
                    },
                  })
                }
                className="w-full"
              />
              <p className="text-xs text-slate-400 mt-1">
                Minimum verifier confidence to confirm duplicate (0.5-1.0)
              </p>
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-300 mb-2">
                Max Neighbors
              </label>
              <input
                type="number"
                min="10"
                max="200"
                value={formData.scan_config.max_neighbors}
                onChange={(e) =>
                  setFormData({
                    ...formData,
                    scan_config: {
                      ...formData.scan_config,
                      max_neighbors: parseInt(e.target.value),
                    },
                  })
                }
                className="w-full px-3 py-2 bg-slate-700 border border-slate-600 rounded-lg text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
              <p className="text-xs text-slate-400 mt-1">
                Maximum number of neighbors to check per chunk (10-200)
              </p>
            </div>

            <div>
              <label className="flex items-center space-x-2">
                <input
                  type="checkbox"
                  checked={formData.scan_config.numeric_conflict_protection}
                  onChange={(e) =>
                    setFormData({
                      ...formData,
                      scan_config: {
                        ...formData.scan_config,
                        numeric_conflict_protection: e.target.checked,
                      },
                    })
                  }
                  className="w-4 h-4 text-blue-600 bg-slate-700 border-slate-600 rounded focus:ring-blue-500"
                />
                <span className="text-sm font-medium text-slate-300">
                  Numeric Conflict Protection
                </span>
              </label>
              <p className="text-xs text-slate-400 mt-1 ml-6">
                Prevent merging chunks with conflicting numeric values
              </p>
            </div>
          </div>
        </div>

        {/* Submit */}
        <div className="flex justify-end space-x-4">
          <Link
            to="/"
            className="px-4 py-2 bg-slate-700 hover:bg-slate-600 text-white rounded-lg font-medium transition-colors"
          >
            Cancel
          </Link>
          <button
            type="submit"
            disabled={loading}
            className="px-4 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-slate-600 disabled:cursor-not-allowed text-white rounded-lg font-medium transition-colors flex items-center"
          >
            {loading ? (
              <>
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                Creating...
              </>
            ) : (
              <>
                <Save className="w-4 h-4 mr-2" />
                Create Scan
              </>
            )}
          </button>
        </div>
      </form>
    </div>
  )
}
