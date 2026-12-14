import React from 'react'
import { motion } from 'framer-motion'

const statConfig = [
  { key: 'total', label: 'Total Deals', gradient: 'linear-gradient(135deg, #8b5cf6, #a855f7)', valueColor: '#fff' },
  { key: 'won', label: 'Won', gradient: 'linear-gradient(135deg, #10b981, #06b6d4)', valueColor: '#22c55e' },
  { key: 'lost', label: 'Lost', gradient: 'linear-gradient(135deg, #ef4444, #f97316)', valueColor: '#ef4444' },
  { key: 'win_rate', label: 'Win Rate', gradient: 'linear-gradient(135deg, #06b6d4, #3b82f6)', valueColor: null },
]

export const CompetitorBreakdown = ({ stats }) => {
  if (!stats) return null

  const { total, won, lost, win_rate, per_competitor } = stats

  return (
    <div style={{ marginBottom: 24 }}>
      <div className="winloss-stats-grid">
        {statConfig.map((stat, idx) => {
          let value = stats[stat.key]
          if (stat.key === 'win_rate') value = value + '%'
          const color = stat.valueColor || (win_rate >= 50 ? '#22c55e' : '#ef4444')

          return (
            <motion.div
              key={stat.key}
              className="glass-card"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: idx * 0.08 }}
              style={{ position: 'relative', overflow: 'hidden', textAlign: 'center', padding: '24px 16px' }}
            >
              <div style={{
                position: 'absolute', top: 0, left: 0, right: 0, height: 4,
                background: stat.gradient, borderRadius: '16px 16px 0 0',
              }} />
              <span style={{ display: 'block', fontSize: 32, fontWeight: 900, color, lineHeight: 1.2 }}>{value}</span>
              <span style={{ fontSize: 11, textTransform: 'uppercase', letterSpacing: '0.08em', color: 'hsla(0,0%,100%,0.35)', fontWeight: 600, marginTop: 4, display: 'block' }}>
                {stat.label}
              </span>
            </motion.div>
          )
        })}
      </div>

      {per_competitor && per_competitor.length > 0 && (
        <div style={{ marginTop: 20 }}>
          <h4 style={{ fontSize: 14, marginBottom: 12, color: 'hsla(0,0%,100%,0.5)' }}>Per Competitor</h4>
          <div className="breakdown-competitor-grid">
            {per_competitor.map((c, idx) => (
              <motion.div
                key={c.competitor_id}
                className="glass-card"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.3 + idx * 0.06 }}
                style={{ padding: 16, position: 'relative', overflow: 'hidden' }}
              >
                <div style={{
                  position: 'absolute', top: 0, left: 0, right: 0, height: 3,
                  background: 'linear-gradient(90deg, #a855f7, #06b6d4)', borderRadius: '16px 16px 0 0',
                }} />
                <div style={{ fontSize: 14, fontWeight: 700, marginBottom: 8 }}>{c.competitor_name}</div>
                <div style={{ display: 'flex', gap: 12, fontSize: 12, color: 'hsla(0,0%,100%,0.4)', marginBottom: 8 }}>
                  <span>{c.total} deals</span>
                  <span style={{ color: '#22c55e' }}>{c.won} won</span>
                  <span style={{ color: '#ef4444' }}>{c.lost} lost</span>
                </div>
                <div style={{ height: 4, borderRadius: 2, background: 'hsla(0,0%,100%,0.06)', marginBottom: 6, overflow: 'hidden' }}>
                  <div style={{ height: '100%', borderRadius: 2, background: 'linear-gradient(90deg, #a855f7, #06b6d4)', width: c.win_rate + '%', transition: 'width 0.8s ease' }} />
                </div>
                <div style={{ fontSize: 11, fontWeight: 700, color: c.win_rate >= 50 ? '#22c55e' : '#ef4444' }}>
                  {c.win_rate}% win rate
                </div>
              </motion.div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
