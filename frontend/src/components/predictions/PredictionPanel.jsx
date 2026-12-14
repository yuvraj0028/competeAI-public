import React, { useState, useEffect, useCallback } from 'react'
import { motion } from 'framer-motion'
import { RefreshCw } from 'lucide-react'
import { PredictionCard } from './PredictionCard'
import { PredictionService } from '../../services/api'

export const PredictionPanel = ({ competitorId }) => {
  const [predictions, setPredictions] = useState([])
  const [loading, setLoading] = useState(true)
  const [generating, setGenerating] = useState(false)

  const fetch = useCallback(() => {
    if (!competitorId) return
    setLoading(true)
    PredictionService.list({ competitor_id: competitorId })
      .then((res) => {
        const data = res?.data || res || []
        setPredictions(Array.isArray(data) ? data.filter((p) => p.is_active) : [])
      })
      .catch(() => setPredictions([]))
      .finally(() => setLoading(false))
  }, [competitorId])

  useEffect(() => { fetch() }, [fetch])

  const handleGenerate = async () => {
    setGenerating(true)
    try {
      await PredictionService.generate()
      setTimeout(fetch, 5000)
    } catch {}
    setGenerating(false)
  }

  const handleDismiss = async (id) => {
    try {
      await PredictionService.update(id, { is_active: false })
      setPredictions((prev) => prev.filter((p) => p.id !== id))
    } catch {}
  }

  if (loading) {
    return <div className="prediction-panel-loading">Loading predictions...</div>
  }

  if (predictions.length === 0) {
    return (
      <div className="prediction-panel-empty">
        <span className="prediction-empty-icon">🔮</span>
        <p>No predictions yet. Predictions are generated weekly based on signal patterns.</p>
      </div>
    )
  }

  return (
    <motion.div className="prediction-panel" initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
      <div className="prediction-panel-header">
        <h3>Crystal Ball</h3>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <span className="prediction-count">{predictions.length} predictions</span>
          <button className="prediction-generate-btn" onClick={handleGenerate} disabled={generating}>
            <RefreshCw size={14} className={generating ? 'spin' : ''} />
            {generating ? 'Generating...' : 'Generate'}
          </button>
        </div>
      </div>
      <div className="prediction-grid">
        {predictions.map((p) => (
          <PredictionCard key={p.id} prediction={p} onDismiss={handleDismiss} />
        ))}
      </div>
    </motion.div>
  )
}
