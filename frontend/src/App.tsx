import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import Connectors from './pages/Connectors'
import ScanConfig from './pages/ScanConfig'
import ClusterReview from './pages/ClusterReview'

function App() {
  return (
    <Router>
      <Layout>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/connectors" element={<Connectors />} />
          <Route path="/scan-config" element={<ScanConfig />} />
          <Route path="/clusters/:runId" element={<ClusterReview />} />
        </Routes>
      </Layout>
    </Router>
  )
}

export default App
