import React, { useState, useEffect } from 'react'
import { X } from 'lucide-react'
import { WinLossService, CompetitorService } from '../../services/api'

export const OutcomeForm = ({ onClose, onCreated }) => {
  const [competitors, setCompetitors] = useState([])
  const [form, setForm] = useState({
    competitor: '',
    deal_name: '',
    outcome: 'won',
    deal_value: '',
    loss_reason: '',
    win_reason: '',
    tags: '',
  })
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    CompetitorService.list().then((data) => {
      setCompetitors(data?.results || data || [])
    }).catch(() => {})
  }, [])

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value })
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setSaving(true)
    setError('')

    const payload = {
      competitor: form.competitor ? parseInt(form.competitor) : null,
      deal_name: form.deal_name,
      outcome: form.outcome,
      deal_value: form.deal_value ? parseFloat(form.deal_value) : null,
      loss_reason: form.loss_reason,
      win_reason: form.win_reason,
      tags: form.tags ? form.tags.split(',').map(t => t.trim()).filter(Boolean) : [],
    }

    try {
      await WinLossService.create(payload)
      onCreated()
    } catch (err) {
      setError(err.message || 'Failed to save outcome')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="status-modal-overlay" onClick={onClose}>
      <div
        className="glass-card"
        onClick={(e) => e.stopPropagation()}
        style={{ maxWidth: 520, width: '100%', margin: 'auto', padding: 0, position: 'relative' }}
      >
        <div style={{ position: 'absolute', top: 0, left: 0, right: 0, height: 4, background: 'linear-gradient(135deg, #8b5cf6, #a855f7)', borderRadius: '16px 16px 0 0' }} />
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '24px 24px 0' }}>
          <h2 style={{ fontSize: 18, fontWeight: 700 }}>Log Deal Outcome</h2>
          <button onClick={onClose} style={{ background: 'none', border: 'none', color: 'hsla(0,0%,100%,0.4)', cursor: 'pointer', padding: 4, borderRadius: 6, transition: 'all 0.2s' }}
            onMouseEnter={(e) => { e.currentTarget.style.color = '#fff'; e.currentTarget.style.background = 'hsla(0,0%,100%,0.05)' }}
            onMouseLeave={(e) => { e.currentTarget.style.color = 'hsla(0,0%,100%,0.4)'; e.currentTarget.style.background = 'transparent' }}
          >
            <X size={20} />
          </button>
        </div>
        {error && (
          <div style={{ margin: '12px 24px 0', padding: '10px 14px', borderRadius: 8, background: 'rgba(239,68,68,0.1)', border: '1px solid rgba(239,68,68,0.2)', color: '#ef4444', fontSize: 13 }}>
            {error}
          </div>
        )}
        <form onSubmit={handleSubmit} style={{ padding: 24 }}>
          <div style={{ marginBottom: 16 }}>
            <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: 'hsla(0,0%,100%,0.5)', marginBottom: 6, textTransform: 'uppercase', letterSpacing: '0.05em' }}>Deal Name *</label>
            <input className="form-input" name="deal_name" value={form.deal_name} onChange={handleChange} required placeholder="e.g. Acme Corp Q2 Renewal" />
          </div>
          <div style={{ marginBottom: 16 }}>
            <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: 'hsla(0,0%,100%,0.5)', marginBottom: 6, textTransform: 'uppercase', letterSpacing: '0.05em' }}>Competitor</label>
            <select className="form-select" name="competitor" value={form.competitor} onChange={handleChange}>
              <option value="">Select competitor (optional)</option>
              {competitors.map((c) => (
                <option key={c.id} value={c.id}>{c.name}</option>
              ))}
            </select>
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
            <div style={{ marginBottom: 16 }}>
              <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: 'hsla(0,0%,100%,0.5)', marginBottom: 6, textTransform: 'uppercase', letterSpacing: '0.05em' }}>Outcome *</label>
              <select className="form-select" name="outcome" value={form.outcome} onChange={handleChange}>
                <option value="won">Won</option>
                <option value="lost">Lost</option>
              </select>
            </div>
            <div style={{ marginBottom: 16 }}>
              <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: 'hsla(0,0%,100%,0.5)', marginBottom: 6, textTransform: 'uppercase', letterSpacing: '0.05em' }}>Deal Value ($)</label>
              <input className="form-input" name="deal_value" type="number" step="0.01" value={form.deal_value} onChange={handleChange} placeholder="0.00" />
            </div>
          </div>
          {form.outcome === 'lost' && (
            <div style={{ marginBottom: 16 }}>
              <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: 'hsla(0,0%,100%,0.5)', marginBottom: 6, textTransform: 'uppercase', letterSpacing: '0.05em' }}>Loss Reason</label>
              <textarea className="form-input form-textarea" name="loss_reason" value={form.loss_reason} onChange={handleChange} placeholder="Why did we lose this deal?" rows={3} />
            </div>
          )}
          {form.outcome === 'won' && (
            <div style={{ marginBottom: 16 }}>
              <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: 'hsla(0,0%,100%,0.5)', marginBottom: 6, textTransform: 'uppercase', letterSpacing: '0.05em' }}>Win Reason</label>
              <textarea className="form-input form-textarea" name="win_reason" value={form.win_reason} onChange={handleChange} placeholder="Why did we win?" rows={3} />
            </div>
          )}
          <div style={{ marginBottom: 24 }}>
            <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: 'hsla(0,0%,100%,0.5)', marginBottom: 6, textTransform: 'uppercase', letterSpacing: '0.05em' }}>Tags (comma-separated)</label>
            <input className="form-input" name="tags" value={form.tags} onChange={handleChange} placeholder="e.g. enterprise, renewal, competitive" />
          </div>
          <div style={{ display: 'flex', gap: 12, justifyContent: 'flex-end' }}>
            <button type="button" className="btn-secondary" onClick={onClose}>Cancel</button>
            <button type="submit" className="btn-primary" disabled={saving}>
              {saving ? 'Saving...' : 'Save Outcome'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
