import React from 'react'
import { Clock } from 'lucide-react'

const impactColors = {
  critical: { bg: 'rgba(239,68,68,0.08)', border: '#ef4444' },
  high: { bg: 'rgba(249,115,22,0.06)', border: '#f97316' },
  medium: { bg: 'rgba(234,179,8,0.05)', border: '#eab308' },
  low: { bg: 'rgba(34,197,94,0.04)', border: '#22c55e' },
}

export const PricingTimeline = ({ data }) => {
  if (!data || data.length === 0) {
    return <div style={{ padding: '40px 20px', textAlign: 'center', color: 'hsla(0,0%,100%,0.3)', fontSize: 13 }}>No pricing changes detected</div>
  }
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 8, maxHeight: 320, overflowY: 'auto' }}>
      {data.map((item, i) => {
        const colors = impactColors[item.impact] || { bg: 'hsla(0,0%,100%,0.02)', border: 'hsla(0,0%,100%,0.1)' }
        return (
          <div
            key={i}
            style={{
              padding: '12px 16px', borderRadius: 10, borderLeft: '3px solid', borderLeftColor: colors.border,
              background: colors.bg, transition: 'all 0.2s',
            }}
            onMouseEnter={(e) => { e.currentTarget.style.background = 'hsla(0,0%,100%,0.04)' }}
            onMouseLeave={(e) => { e.currentTarget.style.background = colors.bg }}
          >
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 4 }}>
              <span style={{ fontSize: 13, fontWeight: 600, color: 'hsla(0,0%,100%,0.8)' }}>{item.competitor}</span>
              <span style={{ fontSize: 11, color: 'hsla(0,0%,100%,0.3)', display: 'flex', alignItems: 'center', gap: 4 }}>
                <Clock size={12} />
                {new Date(item.date).toLocaleDateString()}
              </span>
            </div>
            <div style={{ fontSize: 13, color: 'hsla(0,0%,100%,0.6)', marginBottom: 2 }}>{item.title}</div>
            <div style={{ fontSize: 12, color: 'hsla(0,0%,100%,0.35)' }}>{item.summary}</div>
          </div>
        )
      })}
    </div>
  )
}
