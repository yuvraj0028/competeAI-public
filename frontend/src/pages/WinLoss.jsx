import React, { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { TrendingDown, Plus, Lightbulb, Target, RefreshCw } from 'lucide-react'
import { WinLossService } from '../services/api'
import { OutcomeForm } from '../components/winloss/OutcomeForm'
import { OutcomeTable } from '../components/winloss/OutcomeTable'
import { CompetitorBreakdown } from '../components/winloss/CompetitorBreakdown'
import { InsightCards } from '../components/winloss/InsightCards'

export const WinLoss = () => {
  const [outcomes, setOutcomes] = useState([])
  const [stats, setStats] = useState(null)
  const [insights, setInsights] = useState([])
  const [loading, setLoading] = useState(true)
  const [generating, setGenerating] = useState(false)
  const [showForm, setShowForm] = useState(false)

  const fetchData = () => {
    setLoading(true)
    Promise.all([
      WinLossService.list(),
      WinLossService.stats(),
      WinLossService.insights(),
    ])
      .then(([o, s, i]) => {
        setOutcomes(o?.results || o || [])
        setStats(s || null)
        setInsights(i?.results || i || [])
      })
      .catch(() => {})
      .finally(() => setLoading(false))
  }

  useEffect(() => { fetchData() }, [])

  const handleCreated = () => {
    setShowForm(false)
    fetchData()
  }

  const handleGenerateInsights = async () => {
    setGenerating(true)
    try {
      const res = await WinLossService.generateInsights()
      setInsights(res?.results || res || [])
    } catch {}
    setGenerating(false)
  }

  return (
    <motion.div className="page-content" initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
      <div className="page-header">
        <div>
          <h1 style={{ fontSize: '32px' }}>Win/Loss <span className="text-gradient">Analysis</span></h1>
          <p>Track deal outcomes and get AI-powered competitive insights</p>
        </div>
        <button className="btn-primary" onClick={() => setShowForm(true)}>
          <Plus size={18} /> Log Outcome
        </button>
      </div>

      {showForm && <OutcomeForm onClose={() => setShowForm(false)} onCreated={handleCreated} />}

      {loading ? (
        <div style={{ textAlign: 'center', padding: '100px 0', color: 'hsl(var(--text-dim))' }}>
          <motion.div animate={{ rotate: 360 }} transition={{ repeat: Infinity, duration: 2, ease: 'linear' }} style={{ width: 40, margin: '0 auto 16px' }}>
            <Target size={40} />
          </motion.div>
          <p style={{ fontSize: 14 }}>Loading win/loss data...</p>
        </div>
      ) : (
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
          <CompetitorBreakdown stats={stats} />

          <div className="winloss-grid">
            <motion.div
              className="glass-card"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.15 }}
              style={{ position: 'relative', overflow: 'hidden' }}
            >
              <div style={{
                position: 'absolute', top: 0, left: 0, right: 0, height: 4,
                background: 'linear-gradient(135deg, #8b5cf6, #a855f7)', borderRadius: '16px 16px 0 0',
              }} />
              <div style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: 14, fontWeight: 600, color: 'hsl(var(--text-dim))', marginBottom: 14 }}>
                <TrendingDown size={16} />
                <span>Recent Outcomes</span>
              </div>
              <OutcomeTable outcomes={outcomes} />
            </motion.div>

            <motion.div
              className="glass-card"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
              style={{ position: 'relative', overflow: 'hidden' }}
            >
              <div style={{
                position: 'absolute', top: 0, left: 0, right: 0, height: 4,
                background: 'linear-gradient(135deg, #06b6d4, #3b82f6)', borderRadius: '16px 16px 0 0',
              }} />
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', fontSize: 14, fontWeight: 600, color: 'hsl(var(--text-dim))', marginBottom: 14 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                  <Lightbulb size={16} />
                  <span>AI Insights</span>
                </div>
                <button
                  className="btn-secondary"
                  style={{ fontSize: 12, padding: '4px 12px', display: 'flex', alignItems: 'center', gap: 6 }}
                  onClick={handleGenerateInsights}
                  disabled={generating}
                >
                  <RefreshCw size={13} className={generating ? 'spin' : ''} />
                  {generating ? 'Generating...' : 'Generate'}
                </button>
              </div>
              <InsightCards insights={insights} />
            </motion.div>
          </div>
        </motion.div>
      )}
    </motion.div>
  )
}
