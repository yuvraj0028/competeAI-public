import React, { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { TrendingUp, Activity, BarChart3, DollarSign, Gauge, RefreshCw } from 'lucide-react'
import { AnalyticsService } from '../services/api'
import { SignalFrequencyChart } from '../components/analytics/SignalFrequencyChart'
import { CompetitorHeatmap } from '../components/analytics/CompetitorHeatmap'
import { AdTrajectoryChart } from '../components/analytics/AdTrajectoryChart'
import { PricingTimeline } from '../components/analytics/PricingTimeline'
import { MarketPulseCard } from '../components/analytics/MarketPulseCard'

const PERIODS = [
  { value: '7d', label: '7 Days' },
  { value: '30d', label: '30 Days' },
  { value: '90d', label: '90 Days' },
]

const cards = [
  { key: 'signalFrequency', icon: BarChart3, label: 'Signal Frequency', ChartComponent: SignalFrequencyChart, gradient: 'linear-gradient(135deg, #8b5cf6, #a855f7)', span: 2 },
  { key: 'marketPulse', icon: Gauge, label: 'Market Pulse', ChartComponent: MarketPulseCard, gradient: 'linear-gradient(135deg, #06b6d4, #3b82f6)', span: 1 },
  { key: 'competitorActivity', icon: TrendingUp, label: 'Competitor Activity', ChartComponent: CompetitorHeatmap, gradient: 'linear-gradient(135deg, #10b981, #06b6d4)', span: 1 },
  { key: 'adTrajectory', icon: DollarSign, label: 'Ad Trajectory', ChartComponent: AdTrajectoryChart, gradient: 'linear-gradient(135deg, #f59e0b, #ef4444)', span: 2 },
  { key: 'pricingTimeline', icon: Activity, label: 'Pricing Timeline', ChartComponent: PricingTimeline, gradient: 'linear-gradient(135deg, #a855f7, #ec4899)', span: 2 },
]

export const Analytics = () => {
  const [period, setPeriod] = useState('30d')
  const [loading, setLoading] = useState(true)
  const [data, setData] = useState({
    signalFrequency: [],
    competitorActivity: [],
    adTrajectory: [],
    pricingTimeline: [],
    marketPulse: null,
  })

  const fetchAll = (p) => {
    setLoading(true)
    Promise.all([
      AnalyticsService.signalFrequency(p),
      AnalyticsService.competitorActivity(p),
      AnalyticsService.adTrajectory(p),
      AnalyticsService.pricingTimeline(p),
      AnalyticsService.marketPulse(p),
    ])
      .then(([sf, ca, at, pt, mp]) => {
        setData({
          signalFrequency: sf || [],
          competitorActivity: ca || [],
          adTrajectory: at || [],
          pricingTimeline: pt || [],
          marketPulse: mp || null,
        })
      })
      .catch(() => {})
      .finally(() => setLoading(false))
  }

  useEffect(() => { fetchAll(period) }, [period])

  return (
    <motion.div className="page-content" initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
      <div className="page-header">
        <div>
          <h1 style={{ fontSize: '32px' }}>Trend <span className="text-gradient">Analytics</span></h1>
          <p>Competitive intelligence trends and market pulse</p>
        </div>
        <div className="analytics-period-bar">
          {PERIODS.map((p) => (
            <button
              key={p.value}
              className={`btn-analytics-period ${period === p.value ? 'active' : ''}`}
              onClick={() => setPeriod(p.value)}
            >
              {p.label}
            </button>
          ))}
          <button className="btn-analytics-refresh" onClick={() => fetchAll(period)} title="Refresh">
            <RefreshCw size={16} />
          </button>
        </div>
      </div>

      {loading ? (
        <div style={{ textAlign: 'center', padding: '100px 0', color: 'hsl(var(--text-dim))' }}>
          <motion.div animate={{ rotate: 360 }} transition={{ repeat: Infinity, duration: 2, ease: 'linear' }} style={{ width: 40, margin: '0 auto 16px' }}>
            <RefreshCw size={40} />
          </motion.div>
          <p style={{ fontSize: 14 }}>Loading analytics...</p>
        </div>
      ) : (
        <div className="analytics-grid">
          {cards.map((card, idx) => {
            const Icon = card.icon
            const ChartComponent = card.ChartComponent
            const isCompact = card.compact
            return (
              <motion.div
                key={card.key}
                className="glass-card"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: idx * 0.08 }}
                style={{ gridColumn: card.span === 2 ? 'span 2' : 'span 1', position: 'relative', overflow: 'hidden' }}
              >
                <div style={{
                  position: 'absolute', top: 0, left: 0, right: 0, height: 4,
                  background: card.gradient, borderRadius: '16px 16px 0 0',
                }} />
                <div className="analytics-card-title">
                  <Icon size={16} />
                  <span>{card.label}</span>
                </div>
                <ChartComponent data={data[card.key]} />
              </motion.div>
            )
          })}
        </div>
      )}
    </motion.div>
  )
}
