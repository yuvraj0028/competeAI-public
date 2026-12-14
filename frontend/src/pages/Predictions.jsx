import React, { useState, useEffect, useCallback } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { RefreshCw, TrendingUp, Filter, X } from 'lucide-react'
import { PredictionService } from '../services/api'
import { PredictionCard } from '../components/predictions/PredictionCard'

const CATEGORIES = ['pricing', 'feature', 'messaging', 'expansion', 'hiring']

export const Predictions = () => {
  const [predictions, setPredictions] = useState([])
  const [loading, setLoading] = useState(true)
  const [generating, setGenerating] = useState(false)
  const [activeCategory, setActiveCategory] = useState(null)

  const fetch = useCallback(() => {
    setLoading(true)
    const params = activeCategory ? { category: activeCategory } : {}
    PredictionService.list(params)
      .then((res) => {
        const items = res?.data ? (res.data.results || res.data) : (res.results || res)
        setPredictions(Array.isArray(items) ? items.filter((p) => p.is_active) : [])
      })
      .catch(() => setPredictions([]))
      .finally(() => setLoading(false))
  }, [activeCategory])

  useEffect(() => { fetch() }, [fetch])

  const handleGenerate = async () => {
    setGenerating(true)
    try {
      await PredictionService.generate()
      setTimeout(() => {
        fetch()
        setGenerating(false)
      }, 5000)
    } catch {
      setGenerating(false)
    }
  }

  const handleDismiss = async (id) => {
    try {
      await PredictionService.update(id, { is_active: false })
      setPredictions((prev) => prev.filter((p) => p.id !== id))
    } catch {}
  }

  return (
    <motion.div className="page-content" initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
        <div className="page-header predictions-header">
          <div>
            <h1><TrendingUp size={28} style={{ verticalAlign: 'middle', marginRight: 10 }} />Predictive <span className="text-gradient">Moves</span></h1>
            <p>AI-generated predictions on competitor actions — pricing, features, messaging, and more</p>
          </div>
          <div style={{ display: 'flex', gap: 8 }}>
            <button className="btn-secondary predictions-refresh-btn" onClick={fetch} disabled={loading || generating} style={{ whiteSpace: 'nowrap' }}>
              <RefreshCw size={16} className={loading ? 'spin' : ''} />
              Refresh
            </button>
            <button className="btn-primary predictions-gen-btn" onClick={handleGenerate} disabled={generating} style={{ whiteSpace: 'nowrap' }}>
              <RefreshCw size={16} className={generating ? 'spin' : ''} />
              {generating ? 'Generating...' : 'Generate Predictions'}
            </button>
          </div>
        </div>

      <div className="predictions-filters">
        <button
          className={`predictions-filter-btn ${!activeCategory ? 'active' : ''}`}
          onClick={() => setActiveCategory(null)}
        >
          All
        </button>
        {CATEGORIES.map((cat) => (
          <button
            key={cat}
            className={`predictions-filter-btn ${activeCategory === cat ? 'active' : ''}`}
            onClick={() => setActiveCategory(cat)}
          >
            {cat}
          </button>
        ))}
        {activeCategory && (
          <button className="predictions-filter-clear" onClick={() => setActiveCategory(null)}>
            <X size={14} /> Clear
          </button>
        )}
      </div>

      {loading ? (
        <div className="predictions-loading">
          <div className="slack-loading-ring" />
          <span>Loading predictions...</span>
        </div>
      ) : predictions.length === 0 ? (
        <div className="predictions-empty">
          <TrendingUp size={48} style={{ opacity: 0.2, marginBottom: 16 }} />
          <strong>No predictions yet</strong>
          <p>Click "Generate Predictions" to analyze recent signals and forecast competitor moves.</p>
        </div>
      ) : (
        <div className="predictions-grid">
          <AnimatePresence>
            {predictions.map((p) => (
              <PredictionCard key={p.id} prediction={p} onDismiss={handleDismiss} />
            ))}
          </AnimatePresence>
        </div>
      )}
    </motion.div>
  )
}