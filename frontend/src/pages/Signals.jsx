import React, { useEffect, useState, useMemo } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Radio, Bell, Search, RefreshCw, Eye, CheckCircle, Clock } from 'lucide-react'
import { SignalsService } from '../services/api'

export const Signals = () => {
  const [signals, setSignals] = useState([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState('all')
  const [search, setSearch] = useState('')
  const [markingRead, setMarkingRead] = useState({})

  useEffect(() => {
    fetchSignals()
  }, [])

  const fetchSignals = async () => {
    setLoading(true)
    try {
      const data = await SignalsService.list()
      setSignals(data.results || data)
    } catch (err) {
      console.error('Failed to fetch signals', err)
    } finally {
      setLoading(false)
    }
  }

  const filteredSignals = useMemo(() => {
    return signals.filter(s => {
      const matchesFilter = filter === 'all' || s.impact?.toLowerCase() === filter;
      const matchesSearch = s.title?.toLowerCase().includes(search.toLowerCase()) || 
                           s.summary?.toLowerCase().includes(search.toLowerCase()) ||
                           s.competitor_name?.toLowerCase().includes(search.toLowerCase());
      return matchesFilter && matchesSearch;
    });
  }, [signals, filter, search]);

  const stats = useMemo(() => ({
    unread: signals.filter(s => !s.is_read).length,
    high: signals.filter(s => s.impact?.toLowerCase() === 'high').length,
  }), [signals]);

  return (
    <div className="animate-fade-in">
      <header style={{ marginBottom: '32px', display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '20px' }}>
        <div>
          <h1 style={{ fontSize: '32px', display: 'flex', alignItems: 'center', gap: '12px' }}>
            Intelligence <span className="text-gradient">Feed</span>
            <span style={{ fontSize: '14px', padding: '4px 10px', background: 'hsla(var(--primary), 0.1)', borderRadius: '20px', color: 'hsl(var(--primary))' }}>
              {stats.unread} Unread
            </span>
          </h1>
          <p style={{ color: 'hsl(var(--text-dim))', marginTop: '8px', maxWidth: '500px' }}>
            Live activity stream tracking strategic movements across your competitive landscape.
          </p>
        </div>

        <div style={{ display: 'flex', gap: '12px', flexWrap: 'wrap' }}>
          <div style={{ position: 'relative' }}>
            <Search size={16} style={{ position: 'absolute', left: '12px', top: '50%', transform: 'translateY(-50%)', opacity: 0.5 }} />
            <input 
              type="text" 
              placeholder="Search intel..." 
              className="glass-select"
              style={{ paddingLeft: '38px', width: '240px' }}
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
          
          <select 
            className="glass-select" 
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
          >
            <option value="all">All Levels</option>
            <option value="high">Critical Only</option>
            <option value="medium">Medium+</option>
            <option value="low">Low Impact</option>
          </select>

          <button className="btn-primary" onClick={fetchSignals} disabled={loading} style={{ background: 'hsla(var(--bg-card), 0.5)', border: '1px solid var(--glass-border)' }}>
            <RefreshCw size={16} className={loading ? 'animate-spin' : ''} />
            <span>Sync</span>
          </button>
        </div>
      </header>

      {loading && signals.length === 0 ? (
        <div style={{ textAlign: 'center', padding: '100px', color: 'hsl(var(--text-dim))' }}>
          <motion.div animate={{ rotate: 360 }} transition={{ repeat: Infinity, duration: 2, ease: "linear" }}>
            <RefreshCw size={48} />
          </motion.div>
          <p style={{ marginTop: '16px', letterSpacing: '0.05em' }}>Synchronizing intelligence...</p>
        </div>
      ) : (
        <div className="signals-list" style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          <AnimatePresence mode='popLayout'>
              {filteredSignals.map((signal, i) => (
              <motion.div 
                key={signal.id}
                layout
                className={`glass-card signals-card ${signal.is_read ? '' : 'glow-primary'}`}
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.95 }}
                transition={{ duration: 0.2 }}
                style={{ 
                  display: 'flex', 
                  gap: '16px', 
                  alignItems: 'flex-start',
                  background: signal.is_read ? 'var(--glass-bg)' : 'hsla(var(--primary), 0.05)',
                  padding: '20px 24px'
                }}
              >
                <div className="signals-card-icon" style={{ 
                  width: '20px', 
                  height: '20px', 
                  flexShrink: 0,
                  color: signal.impact?.toLowerCase() === 'high' ? 'hsl(var(--danger))' : 'hsl(var(--primary))',
                  marginTop: '4px'
                }}>
                  {signal.impact?.toLowerCase() === 'high' ? <Bell size={18} /> : <Radio size={18} />}
                </div>

                <div style={{ flex: 1, minWidth: 0 }}>
                  <div className="signals-card-header" style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '4px' }}>
                    <h4 style={{ 
                      fontSize: '18px', 
                      color: signal.is_read ? 'hsl(var(--text-dim))' : 'white',
                      flex: 1,
                      minWidth: 0,
                      whiteSpace: 'nowrap',
                      overflow: 'hidden',
                      textOverflow: 'ellipsis'
                    }}>
                      {signal.title}
                    </h4>
                    <span className={`badge badge-${signal.impact?.toLowerCase() || 'low'}`} style={{ flexShrink: 0 }}>
                      {signal.impact}
                    </span>
                    <div className="signals-actions" style={{ flexShrink: 0 }}>
                      {!signal.is_read ? (
                        <button 
                          className="btn-primary"
                          disabled={markingRead[signal.id]}
                          style={{ padding: '8px 16px', fontSize: '12px', background: 'hsla(var(--primary), 0.1)', border: '1px solid hsla(var(--primary), 0.3)', color: 'hsl(var(--primary))', opacity: markingRead[signal.id] ? 0.7 : 1, cursor: markingRead[signal.id] ? 'not-allowed' : 'pointer' }}
                          onClick={async () => {
                            setMarkingRead(prev => ({...prev, [signal.id]: true}));
                            try {
                              await SignalsService.markRead(signal.id);
                              fetchSignals();
                            } finally {
                              setMarkingRead(prev => ({...prev, [signal.id]: false}));
                            }
                          }}
                        >
                          <Eye size={14} />
                          <span>{markingRead[signal.id] ? 'Marking...' : 'Mark Seen'}</span>
                        </button>
                      ) : (
                        <span style={{ display: 'inline-flex', alignItems: 'center', gap: '6px', padding: '8px 16px', fontSize: '12px', fontWeight: 500, borderRadius: '10px', background: 'hsla(140, 50%, 40%, 0.1)', border: '1px solid hsla(140, 50%, 40%, 0.25)', color: 'hsl(140, 50%, 60%)' }}>
                          <CheckCircle size={14} />
                          <span>Seen</span>
                        </span>
                      )}
                    </div>
                  </div>

                  <div className="signals-card-meta" style={{ display: 'flex', gap: '12px', fontSize: '12px', alignItems: 'center', marginBottom: '8px', flexWrap: 'wrap' }}>
                    <span style={{ color: 'hsl(var(--primary))', fontWeight: 600 }}>{signal.competitor_name}</span>
                    <span style={{ opacity: 0.5 }}>•</span>
                    <span style={{ opacity: 0.5 }}>{signal.signal_type.replace('_', ' ')}</span>
                    <span style={{ opacity: 0.5 }}>•</span>
                    <span style={{ display: 'flex', alignItems: 'center', gap: '4px', opacity: 0.5, whiteSpace: 'nowrap' }}>
                      <Clock size={12} />
                      {new Date(signal.created_at).toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' })}
                    </span>
                  </div>

                  <p className="signals-card-body" style={{ 
                    color: signal.is_read ? 'hsla(var(--text-dim), 0.6)' : 'hsl(var(--text-dim))', 
                    fontSize: '14px', 
                    lineHeight: '1.6',
                    margin: 0
                  }}>
                    {signal.summary}
                  </p>
                </div>
              </motion.div>
            ))}
          </AnimatePresence>
          
          {filteredSignals.length === 0 && (
            <div className="glass-card signals-empty" style={{ textAlign: 'center', padding: '80px 20px', display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
              <div style={{ width: '80px', height: '80px', borderRadius: '50%', background: 'hsla(var(--primary), 0.05)', display: 'flex', alignItems: 'center', justifyContent: 'center', marginBottom: '24px', color: 'hsl(var(--primary))', opacity: 0.5 }}>
                <Search size={40} />
              </div>
              <h3 style={{ fontSize: '20px', marginBottom: '8px' }}>No Intel Found</h3>
              <p style={{ color: 'hsl(var(--text-dim))', fontSize: '14px' }}>Try adjusting your filters or follow more competitors.</p>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
