import React from 'react'

export const MarketPulseCard = ({ data }) => {
  if (!data) {
    return <div className="analytics-empty">Insufficient data</div>
  }

  const { score, breakdown } = data
  const scoreColor = score >= 70 ? '#22c55e' : score >= 40 ? '#eab308' : '#ef4444'

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
      <div style={{ display: 'flex', alignItems: 'baseline', justifyContent: 'center', gap: 2, padding: '4px 0 2px' }}>
        <span style={{ fontSize: 40, fontWeight: 900, lineHeight: 1, color: scoreColor }}>{score}</span>
        <span style={{ fontSize: 13, fontWeight: 600, opacity: 0.35 }}>/100</span>
      </div>
      <div style={{ height: 5, borderRadius: 3, background: 'hsla(0,0%,100%,0.06)', overflow: 'hidden' }}>
        <div style={{ height: '100%', borderRadius: 3, background: scoreColor, width: `${score}%`, transition: 'width 1s ease' }} />
      </div>
      {breakdown && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 5 }}>
          {[
            { label: 'Signal Velocity', value: breakdown.signal_velocity },
            { label: 'Competitor Breadth', value: breakdown.competitor_breadth },
            { label: 'Ad Intensity', value: breakdown.ad_intensity },
            { label: 'Change Severity', value: breakdown.change_severity },
          ].map((item) => (
            <div key={item.label} style={{ display: 'flex', justifyContent: 'space-between', fontSize: 11, color: 'hsla(0,0%,100%,0.5)' }}>
              <span>{item.label}</span>
              <span style={{ fontWeight: 700, color: 'hsla(0,0%,100%,0.8)' }}>{item.value}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
