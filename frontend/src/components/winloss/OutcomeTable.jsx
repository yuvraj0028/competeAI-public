import React from 'react'
import { Trophy, TrendingDown, Trash2 } from 'lucide-react'
import { WinLossService } from '../../services/api'

export const OutcomeTable = ({ outcomes }) => {
  if (!outcomes || outcomes.length === 0) {
    return (
      <div style={{ textAlign: 'center', padding: '40px 20px', color: 'hsla(0,0%,100%,0.3)', fontSize: 13, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 12 }}>
        <Trophy size={32} style={{ opacity: 0.3 }} />
        <p>No outcomes logged yet. Log your first deal to start tracking.</p>
      </div>
    )
  }

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this outcome?')) return
    try {
      await WinLossService.delete(id)
      window.location.reload()
    } catch (e) {
      console.error('Delete failed', e)
    }
  }

  return (
    <div style={{ overflowX: 'auto' }}>
      <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 13 }}>
        <thead>
          <tr>
            <th style={{ textAlign: 'left', padding: '8px 12px', fontSize: 11, textTransform: 'uppercase', letterSpacing: '0.06em', color: 'hsla(0,0%,100%,0.3)', fontWeight: 600, borderBottom: '1px solid hsla(0,0%,100%,0.05)' }}>Deal</th>
            <th style={{ textAlign: 'left', padding: '8px 12px', fontSize: 11, textTransform: 'uppercase', letterSpacing: '0.06em', color: 'hsla(0,0%,100%,0.3)', fontWeight: 600, borderBottom: '1px solid hsla(0,0%,100%,0.05)' }}>Competitor</th>
            <th style={{ textAlign: 'left', padding: '8px 12px', fontSize: 11, textTransform: 'uppercase', letterSpacing: '0.06em', color: 'hsla(0,0%,100%,0.3)', fontWeight: 600, borderBottom: '1px solid hsla(0,0%,100%,0.05)' }}>Outcome</th>
            <th style={{ textAlign: 'left', padding: '8px 12px', fontSize: 11, textTransform: 'uppercase', letterSpacing: '0.06em', color: 'hsla(0,0%,100%,0.3)', fontWeight: 600, borderBottom: '1px solid hsla(0,0%,100%,0.05)' }}>Value</th>
            <th style={{ textAlign: 'right', padding: '8px 12px', fontSize: 11, textTransform: 'uppercase', letterSpacing: '0.06em', color: 'hsla(0,0%,100%,0.3)', fontWeight: 600, borderBottom: '1px solid hsla(0,0%,100%,0.05)' }}>Date</th>
            <th style={{ width: 40, padding: '8px 12px', borderBottom: '1px solid hsla(0,0%,100%,0.05)' }}></th>
          </tr>
        </thead>
        <tbody>
          {outcomes.map((o) => (
            <tr key={o.id} style={{ transition: 'background 0.2s' }}
              onMouseEnter={(e) => e.currentTarget.style.background = 'hsla(0,0%,100%,0.02)'}
              onMouseLeave={(e) => e.currentTarget.style.background = 'transparent'}
            >
              <td style={{ padding: '10px 12px', borderBottom: '1px solid hsla(0,0%,100%,0.03)', fontWeight: 600, color: 'hsla(0,0%,100%,0.9)' }}>{o.deal_name}</td>
              <td style={{ padding: '10px 12px', borderBottom: '1px solid hsla(0,0%,100%,0.03)', color: 'hsla(0,0%,100%,0.7)' }}>{o.competitor_name || '—'}</td>
              <td style={{ padding: '10px 12px', borderBottom: '1px solid hsla(0,0%,100%,0.03)' }}>
                <span style={{
                  display: 'inline-flex', alignItems: 'center', gap: 4, padding: '3px 10px',
                  borderRadius: 6, fontSize: 11, fontWeight: 700, textTransform: 'uppercase',
                  background: o.outcome === 'won' ? 'rgba(34,197,94,0.1)' : 'rgba(239,68,68,0.1)',
                  color: o.outcome === 'won' ? '#22c55e' : '#ef4444',
                }}>
                  {o.outcome === 'won' ? <Trophy size={12} /> : <TrendingDown size={12} />}
                  {o.outcome}
                </span>
              </td>
              <td style={{ padding: '10px 12px', borderBottom: '1px solid hsla(0,0%,100%,0.03)', color: 'hsla(0,0%,100%,0.7)' }}>{o.deal_value ? `$${Number(o.deal_value).toLocaleString()}` : '—'}</td>
              <td style={{ padding: '10px 12px', borderBottom: '1px solid hsla(0,0%,100%,0.03)', fontSize: 12, color: 'hsla(0,0%,100%,0.3)', textAlign: 'right' }}>{new Date(o.created_at).toLocaleDateString()}</td>
              <td style={{ padding: '10px 12px', borderBottom: '1px solid hsla(0,0%,100%,0.03)', textAlign: 'center' }}>
                <button onClick={() => handleDelete(o.id)} title="Delete"
                  style={{ background: 'none', border: 'none', color: 'hsla(0,0%,100%,0.15)', cursor: 'pointer', padding: 4, borderRadius: 4, transition: 'all 0.2s' }}
                  onMouseEnter={(e) => { e.currentTarget.style.color = '#ef4444'; e.currentTarget.style.background = 'rgba(239,68,68,0.1)' }}
                  onMouseLeave={(e) => { e.currentTarget.style.color = 'hsla(0,0%,100%,0.15)'; e.currentTarget.style.background = 'transparent' }}
                >
                  <Trash2 size={14} />
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
