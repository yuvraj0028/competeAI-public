import React from 'react'
import { motion } from 'framer-motion'
import { Shield, Target, AlertTriangle, Lightbulb, TrendingUp } from 'lucide-react'

const winProbMeta = (p) => {
  if (p >= 70) return { color: '#22c55e', label: 'Strong', bg: 'hsla(142, 70%, 45%, 0.12)' }
  if (p >= 40) return { color: '#eab308', label: 'Moderate', bg: 'hsla(45, 100%, 50%, 0.12)' }
  return { color: '#ef4444', label: 'Weak', bg: 'hsla(0, 100%, 60%, 0.12)' }
}

export const CompetitorSection = ({ competitor, index }) => {
  const wp = competitor.win_probability ?? 50
  const meta = winProbMeta(wp)

  return (
    <motion.div
      className="rfp-competitor-card"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: (index || 0) * 0.1 }}
      whileHover={{ y: -3 }}
      style={{ '--accent': meta.color }}
    >
      <div className="rfp-comp-header">
        <div className="rfp-comp-avatar" style={{ background: meta.bg, color: meta.color }}>
          {competitor.name.charAt(0)}
        </div>
        <div className="rfp-comp-header-info">
          <h3>{competitor.name}</h3>
          <div className="rfp-comp-badges">
            <span className="rfp-comp-badge" style={{ background: meta.bg, color: meta.color }}>
              <TrendingUp size={10} />
              {meta.label}
            </span>
          </div>
        </div>
        <div className="rfp-comp-win-ring" style={{ borderColor: meta.color }}>
          <span style={{ color: meta.color }}>{wp}%</span>
        </div>
      </div>

      <div className="rfp-win-prob-bar">
        <div className="rfp-win-prob-track">
          <motion.div
            className="rfp-win-prob-fill"
            initial={{ width: 0 }}
            animate={{ width: `${wp}%` }}
            transition={{ duration: 0.8, ease: 'easeOut', delay: 0.3 }}
            style={{ background: `linear-gradient(90deg, ${meta.color}, ${meta.color}88)` }}
          />
        </div>
      </div>

      <p className="rfp-comp-approach">{competitor.approach}</p>

      {competitor.differentiators?.length > 0 && (
        <div className="rfp-comp-section">
          <strong><Shield size={12} /> Differentiators</strong>
          <ul>{competitor.differentiators.map((d, i) => <li key={i}>{d}</li>)}</ul>
        </div>
      )}

      {competitor.win_themes?.length > 0 && (
        <div className="rfp-comp-section">
          <strong><Target size={12} /> Win Themes</strong>
          <ul>{competitor.win_themes.map((t, i) => <li key={i}>{t}</li>)}</ul>
        </div>
      )}

      {competitor.risk_flags?.length > 0 && (
        <div className="rfp-comp-section rfp-risk">
          <strong><AlertTriangle size={12} /> Risk Flags</strong>
          <ul>{competitor.risk_flags.map((r, i) => <li key={i}>{r}</li>)}</ul>
        </div>
      )}

      {competitor.response_strategies?.length > 0 && (
        <div className="rfp-comp-section">
          <strong><Lightbulb size={12} /> Response Strategies</strong>
          {competitor.response_strategies.map((rs, i) => (
            <div key={i} className="rfp-strategy-item">
              <em>{rs.section}</em>
              {rs.strategy}
            </div>
          ))}
        </div>
      )}
    </motion.div>
  )
}