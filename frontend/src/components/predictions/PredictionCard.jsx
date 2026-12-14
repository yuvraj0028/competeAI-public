import React from 'react'
import { motion } from 'framer-motion'

const categoryIcons = {
  pricing: '💰',
  feature: '🚀',
  messaging: '📢',
  expansion: '🌍',
  hiring: '👥',
}

const confidenceColor = (c) => {
  if (c >= 0.8) return '#22c55e'
  if (c >= 0.6) return '#eab308'
  return '#ef4444'
}

export const PredictionCard = ({ prediction, onDismiss }) => {
  const confidencePct = Math.round(prediction.confidence * 100)

  return (
    <motion.div
      className="prediction-card"
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      layout
    >
      <div className="prediction-card-header">
        <span className="prediction-category-icon">
          {categoryIcons[prediction.category] || '🔮'}
        </span>
        <span className="prediction-category-label">{prediction.category}</span>
      </div>

      <h4 className="prediction-action">{prediction.predicted_action}</h4>

      <div className="prediction-meta">
        <span className="prediction-timeframe">{prediction.expected_timeframe}</span>
        <span
          className="prediction-confidence"
          style={{ color: confidenceColor(prediction.confidence) }}
        >
          {confidencePct}% confidence
        </span>
      </div>

      <div className="prediction-confidence-bar">
        <div
          className="prediction-confidence-fill"
          style={{
            width: `${confidencePct}%`,
            background: confidenceColor(prediction.confidence),
          }}
        />
      </div>

      <p className="prediction-reasoning">{prediction.reasoning}</p>

      {prediction.supporting_signals?.length > 0 && (
        <details className="prediction-signals">
          <summary>Supporting Signals ({prediction.supporting_signals.length})</summary>
          <ul>
            {prediction.supporting_signals.map((s, i) => (
              <li key={i}>{s}</li>
            ))}
          </ul>
        </details>
      )}

      {onDismiss && (
        <button className="prediction-dismiss" onClick={() => onDismiss(prediction.id)}>
          Dismiss
        </button>
      )}
    </motion.div>
  )
}
