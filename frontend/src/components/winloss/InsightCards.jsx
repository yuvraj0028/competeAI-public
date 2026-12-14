import React from 'react'
import { Lightbulb, AlertTriangle, Target, BookOpen } from 'lucide-react'

const insightIcons = {
  pattern: AlertTriangle,
  strategy: Target,
  recommendation: BookOpen,
}

const insightColors = {
  pattern: { bg: 'rgba(239,68,68,0.06)', border: 'rgba(239,68,68,0.2)', color: '#ef4444', gradient: 'linear-gradient(135deg, #ef4444, #f97316)' },
  strategy: { bg: 'rgba(34,197,94,0.06)', border: 'rgba(34,197,94,0.2)', color: '#22c55e', gradient: 'linear-gradient(135deg, #10b981, #06b6d4)' },
  recommendation: { bg: 'rgba(168,85,247,0.06)', border: 'rgba(168,85,247,0.2)', color: '#a855f7', gradient: 'linear-gradient(135deg, #8b5cf6, #a855f7)' },
}

export const InsightCards = ({ insights }) => {
  if (!insights || insights.length === 0) {
    return (
      <div style={{ textAlign: 'center', padding: '40px 20px', color: 'hsla(0,0%,100%,0.3)', fontSize: 13, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 12 }}>
        <Lightbulb size={32} style={{ opacity: 0.3 }} />
        <p>No AI insights yet. Log more outcomes to unlock competitive analysis.</p>
      </div>
    )
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 12, maxHeight: 400, overflowY: 'auto' }}>
      {insights.map((insight) => {
        const colors = insightColors[insight.insight_type] || insightColors.recommendation
        const Icon = insightIcons[insight.insight_type] || Lightbulb
        return (
          <div
            key={insight.id}
            style={{
              padding: 0, borderRadius: 10, border: '1px solid', borderColor: colors.border,
              background: colors.bg, overflow: 'hidden',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 6, padding: '12px 14px 0', fontSize: 11, fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.05em', color: colors.color }}>
              <Icon size={14} />
              <span>{insight.insight_type}</span>
              {insight.competitor_name && (
                <span style={{ opacity: 0.6, marginLeft: 'auto', fontWeight: 500, textTransform: 'none' }}>vs {insight.competitor_name}</span>
              )}
            </div>
            <div style={{ padding: '6px 14px 10px', fontSize: 13, color: 'hsla(0,0%,100%,0.7)', lineHeight: 1.5, whiteSpace: 'pre-wrap' }}>
              {insight.content}
            </div>
            <div style={{ padding: '0 14px 10px', fontSize: 10, color: 'hsla(0,0%,100%,0.2)' }}>
              Based on {insight.source_outcomes_count} outcomes
            </div>
          </div>
        )
      })}
    </div>
  )
}
