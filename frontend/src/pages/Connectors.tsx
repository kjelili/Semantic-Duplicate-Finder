import { useEffect, useState } from 'react'
import { Database, CheckCircle, XCircle, AlertCircle } from 'lucide-react'
import { apiClient } from '../lib/api'

interface ConnectorType {
  type: string
  name: string
  description: string
  fields: string[]
}

export default function Connectors() {
  const [connectors, setConnectors] = useState<ConnectorType[]>([])
  const [selectedConnector, setSelectedConnector] = useState<ConnectorType | null>(null)
  const [config, setConfig] = useState<Record<string, string>>({})
  const [testing, setTesting] = useState(false)
  const [testResult, setTestResult] = useState<{ success: boolean; message?: string } | null>(null)

  useEffect(() => {
    loadConnectors()
  }, [])

  const loadConnectors = async () => {
    try {
      const response = await apiClient.getConnectorTypes()
      setConnectors(response.data.connectors)
    } catch (error) {
      console.error('Failed to load connectors:', error)
    }
  }

  const handleTest = async () => {
    if (!selectedConnector) return

    setTesting(true)
    setTestResult(null)

    try {
      const response = await apiClient.testConnector({
        type: selectedConnector.type,
        config,
      })
      setTestResult({ success: true, message: response.data.message })
    } catch (error: any) {
      setTestResult({
        success: false,
        message: error.response?.data?.detail || 'Connection test failed',
      })
    } finally {
      setTesting(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold text-white">Connectors</h2>
        <p className="text-slate-400 mt-1">Configure vector database connections</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Connector Types */}
        <div className="bg-slate-800 rounded-lg border border-slate-700">
          <div className="px-6 py-4 border-b border-slate-700">
            <h3 className="text-lg font-semibold text-white">Available Connectors</h3>
          </div>
          <div className="divide-y divide-slate-700">
            {connectors.map((connector) => (
              <button
                key={connector.type}
                onClick={() => {
                  setSelectedConnector(connector)
                  setConfig({})
                  setTestResult(null)
                }}
                className={`w-full px-6 py-4 text-left hover:bg-slate-700/50 transition-colors ${
                  selectedConnector?.type === connector.type ? 'bg-slate-700/50' : ''
                }`}
              >
                <div className="flex items-start space-x-3">
                  <Database className="w-5 h-5 text-blue-400 mt-0.5" />
                  <div className="flex-1">
                    <h4 className="text-white font-medium">{connector.name}</h4>
                    <p className="text-slate-400 text-sm mt-1">{connector.description}</p>
                  </div>
                </div>
              </button>
            ))}
          </div>
        </div>

        {/* Configuration Form */}
        <div className="bg-slate-800 rounded-lg border border-slate-700">
          <div className="px-6 py-4 border-b border-slate-700">
            <h3 className="text-lg font-semibold text-white">Configuration</h3>
          </div>
          <div className="p-6">
            {selectedConnector ? (
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-slate-300 mb-2">
                    Connector Type
                  </label>
                  <div className="px-3 py-2 bg-slate-700 rounded-lg text-white">
                    {selectedConnector.name}
                  </div>
                </div>

                {selectedConnector.fields.map((field) => (
                  <div key={field}>
                    <label className="block text-sm font-medium text-slate-300 mb-2">
                      {field.replace('_', ' ').replace(/\b\w/g, (l) => l.toUpperCase())}
                    </label>
                    <input
                      type={field.includes('password') ? 'password' : 'text'}
                      value={config[field] || ''}
                      onChange={(e) => setConfig({ ...config, [field]: e.target.value })}
                      className="w-full px-3 py-2 bg-slate-700 border border-slate-600 rounded-lg text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
                      placeholder={`Enter ${field}`}
                    />
                  </div>
                ))}

                {testResult && (
                  <div
                    className={`p-4 rounded-lg flex items-start space-x-2 ${
                      testResult.success
                        ? 'bg-green-500/10 border border-green-500/20'
                        : 'bg-red-500/10 border border-red-500/20'
                    }`}
                  >
                    {testResult.success ? (
                      <CheckCircle className="w-5 h-5 text-green-400 mt-0.5" />
                    ) : (
                      <XCircle className="w-5 h-5 text-red-400 mt-0.5" />
                    )}
                    <div className="flex-1">
                      <p
                        className={`text-sm font-medium ${
                          testResult.success ? 'text-green-400' : 'text-red-400'
                        }`}
                      >
                        {testResult.success ? 'Connection Successful' : 'Connection Failed'}
                      </p>
                      {testResult.message && (
                        <p className="text-sm text-slate-400 mt-1">{testResult.message}</p>
                      )}
                    </div>
                  </div>
                )}

                <button
                  onClick={handleTest}
                  disabled={testing}
                  className="w-full px-4 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-slate-600 disabled:cursor-not-allowed text-white rounded-lg font-medium transition-colors flex items-center justify-center"
                >
                  {testing ? (
                    <>
                      <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                      Testing...
                    </>
                  ) : (
                    <>
                      <Database className="w-4 h-4 mr-2" />
                      Test Connection
                    </>
                  )}
                </button>
              </div>
            ) : (
              <div className="text-center py-12 text-slate-400">
                <AlertCircle className="w-12 h-12 mx-auto mb-4 text-slate-500" />
                <p>Select a connector to configure</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
