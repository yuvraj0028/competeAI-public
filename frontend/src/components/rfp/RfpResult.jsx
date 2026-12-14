import React from 'react'
import { motion } from 'framer-motion'
import { FileText, TrendingUp, Shield, DollarSign, Lock, ChevronDown, BarChart3 } from 'lucide-react'
import { CompetitorSection } from './CompetitorSection'

export const RfpResult = ({ result }) => {
  const data = typeof result === 'object' && result.data ? result.data : result
  const analysis = data?.result || data
  const competitors = analysis?.competitors || []
  const sections = data?.parsed_sections?.sections || []

  return (
    <motion.div className="rfp-result" initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
      <div className="rfp-result-hero">
        <div className="rfp-result-hero-icon">
          <BarChart3 size={24} />
        </div>
        <div>
          <h2>Analysis Complete</h2>
          <p>
            {competitors.length > 0
              ? `Detected ${competitors.length} competitor${competitors.length > 1 ? 's' : ''} — see detailed breakdown below`
              : 'No specific competitors detected in the RFP text'}
          </p>
        </div>
      </div>

      {analysis.overall_recommendation && (
        <div className="rfp-recommendation">
          <div className="rfp-recommendation-badge">AI Strategy</div>
          <h3>Overall Recommendation</h3>
          <p>{analysis.overall_recommendation}</p>
        </div>
      )}

      {competitors.length > 0 && (
        <div className="rfp-competitors-section">
          <div className="rfp-competitors-section-header">
            <h3>Competitor Analysis</h3>
            <span className="rfp-section-count">{competitors.length}</span>
          </div>
          <div className="rfp-competitors-grid">
            {competitors.map((comp, i) => (
              <CompetitorSection key={i} competitor={comp} index={i} />
            ))}
          </div>
        </div>
      )}

      <div className="rfp-insights-grid">
        {analysis.key_technical_advantages?.length > 0 && (
          <div className="rfp-insight-card">
            <div className="rfp-insight-card-header">
              <div className="rfp-insight-card-icon" style={{ background: 'hsla(190, 80%, 50%, 0.12)', color: 'hsl(190, 80%, 50%)' }}>
                <Shield size={16} />
              </div>
              <h4>Technical Advantages</h4>
            </div>
            <ul>{analysis.key_technical_advantages.map((a, i) => <li key={i}>{a}</li>)}</ul>
          </div>
        )}
        {analysis.commercial_considerations?.length > 0 && (
          <div className="rfp-insight-card">
            <div className="rfp-insight-card-header">
              <div className="rfp-insight-card-icon" style={{ background: 'hsla(45, 100%, 50%, 0.12)', color: 'hsl(45, 100%, 50%)' }}>
                <DollarSign size={16} />
              </div>
              <h4>Commercial</h4>
            </div>
            <ul>{analysis.commercial_considerations.map((c, i) => <li key={i}>{c}</li>)}</ul>
          </div>
        )}
        {analysis.security_compliance_notes?.length > 0 && (
          <div className="rfp-insight-card">
            <div className="rfp-insight-card-header">
              <div className="rfp-insight-card-icon" style={{ background: 'hsla(0, 100%, 60%, 0.12)', color: 'hsl(0, 100%, 60%)' }}>
                <Lock size={16} />
              </div>
              <h4>Security & Compliance</h4>
            </div>
            <ul>{analysis.security_compliance_notes.map((s, i) => <li key={i}>{s}</li>)}</ul>
          </div>
        )}
      </div>

      {sections.length > 0 && (
        <div className="rfp-sections">
          <div className="rfp-sections-header">
            <FileText size={16} />
            <h3>Parsed RFP Sections</h3>
            <span className="rfp-section-count">{sections.length}</span>
          </div>
          {sections.map((sec, i) => (
            <details key={i} className="rfp-section-details">
              <summary>
                <span>{sec.heading}</span>
                <ChevronDown size={14} className="rfp-section-chevron" />
              </summary>
              <p>{sec.content}</p>
            </details>
          ))}
        </div>
      )}
    </motion.div>
  )
}