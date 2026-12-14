import React, { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { Activity, AlertTriangle, Users, Newspaper, ExternalLink, Sparkles, TrendingUp, Megaphone } from 'lucide-react'
import { SignalsService, CompetitorService, AuthService } from '../services/api'
import { Link } from 'react-router-dom'

export const Dashboard = () => {
  const [stats, setStats] = useState([
    { label: 'Total Signals', value: '-', icon: <Activity size={24} />, color: '--primary', gradient: 'linear-gradient(135deg, #8b5cf6, #a855f7)' },
    { label: 'High Severity', value: '-', icon: <AlertTriangle size={24} />, color: '--danger', gradient: 'linear-gradient(135deg, #ef4444, #f97316)' },
    { label: 'Active Targets', value: '-', icon: <Users size={24} />, color: '--secondary', gradient: 'linear-gradient(135deg, #06b6d4, #3b82f6)' },
    { label: 'System Status', value: '-', icon: <Newspaper size={24} />, color: '--success', gradient: 'linear-gradient(135deg, #10b981, #06b6d4)' },
  ])
  const [recentSignals, setRecentSignals] = useState([])
  const [loading, setLoading] = useState(true)
  const user = AuthService.getCurrentUser()

  useEffect(() => {
    Promise.all([
      SignalsService.list({ limit: 5 }),
      CompetitorService.list()
    ]).then(([signalData, compData]) => {
      const signals = Array.isArray(signalData?.results) ? signalData.results : (Array.isArray(signalData) ? signalData : [])
      const competitors = Array.isArray(compData?.results) ? compData.results : (Array.isArray(compData) ? compData : [])
      const highImpact = signals.filter(s => s?.impact?.toLowerCase() === 'high').length
      
      setStats([
        { label: 'Total Signals', value: signals.length.toString(), icon: <Activity size={24} />, color: '--primary', gradient: 'linear-gradient(135deg, #8b5cf6, #a855f7)' },
        { label: 'High Severity', value: highImpact.toString(), icon: <AlertTriangle size={24} />, color: '--danger', gradient: 'linear-gradient(135deg, #ef4444, #f97316)' },
        { label: 'Active Targets', value: competitors.length.toString(), icon: <Users size={24} />, color: '--secondary', gradient: 'linear-gradient(135deg, #06b6d4, #3b82f6)' },
        { label: 'System Status', value: 'Live', icon: <Newspaper size={24} />, color: '--success', gradient: 'linear-gradient(135deg, #10b981, #06b6d4)' },
      ])
      setRecentSignals(signals.slice(0, 5))
      setLoading(false)
    }).catch(err => {
      console.error('Dashboard sync failed', err)
      setLoading(false)
    })
  }, [])

  const greeting = () => {
    return 'Welcome'
  }

  return (
    <div className="animate-fade-in">
      <header style={{ marginBottom: '28px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '8px' }}>
          <motion.div
            animate={{ rotate: [0, 10, -10, 0] }}
            transition={{ duration: 2, repeat: Infinity, repeatDelay: 5 }}
          >
            <Sparkles size={28} style={{ color: 'hsl(var(--primary))' }} />
          </motion.div>
          <h1 style={{ fontSize: '32px' }}>
            {greeting()}, <span className="text-gradient">{(user?.first_name || user?.last_name) ? `${user?.first_name || ''} ${user?.last_name || ''}`.trim() : 'Commander'}</span>
          </h1>
        </div>
        <p style={{ color: 'hsl(var(--text-dim))', marginTop: '4px' }}>Your competitive intelligence dashboard. Here's what's happening.</p>
      </header>

      <div className="stats-grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '12px', marginBottom: '24px' }}>
        {stats.map((stat, i) => (
          <motion.div 
            key={stat.label}
            className="glass-card dashboard-stat-card"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.1 }}
            style={{ position: 'relative', overflow: 'hidden' }}
          >
            <div style={{ 
              position: 'absolute', top: 0, left: 0, right: 0, height: '4px',
              background: stat.gradient, borderRadius: '16px 16px 0 0',
            }} />
            <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
              <div style={{ 
                padding: '14px', borderRadius: '14px', 
                background: stat.gradient, color: 'white',
                boxShadow: `0 4px 20px rgba(0,0,0,0.3)`,
              }}>
                {stat.icon}
              </div>
              <div>
                <p style={{ fontSize: '13px', color: 'hsl(var(--text-dim))', fontWeight: 500, textTransform: 'uppercase', letterSpacing: '0.03em' }}>{stat.label}</p>
                <h3 style={{ fontSize: '30px', marginTop: '2px', fontWeight: 800 }}>{stat.value}</h3>
              </div>
            </div>
          </motion.div>
        ))}
      </div>

      <div className="dashboard-main" style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '16px' }}>
        <div className="glass-card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
            <h3 style={{ fontSize: '18px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <TrendingUp size={18} style={{ color: 'hsl(var(--primary))' }} />
              Recent Signals
            </h3>
            <Link to="/signals" style={{ fontSize: '13px', color: 'hsl(var(--primary))', textDecoration: 'none', display: 'flex', alignItems: 'center', gap: '4px' }}>
              View All <ExternalLink size={14} />
            </Link>
          </div>
          
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            {recentSignals.map((signal, idx) => (
              <motion.div 
                key={signal.id} 
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: idx * 0.05 }}
                style={{ padding: '14px 16px', borderRadius: '12px', background: 'hsla(0,0%,100%,0.02)', border: '1px solid var(--glass-border)', display: 'flex', justifyContent: 'space-between', alignItems: 'center', transition: 'all 0.2s' }}
              >
                <div>
                  <p style={{ fontSize: '14px', fontWeight: 600 }}>{signal.title}</p>
                  <p style={{ fontSize: '12px', opacity: 0.5 }}>{signal.competitor_name} • {new Date(signal.created_at).toLocaleDateString()}</p>
                </div>
                <span className={`badge badge-${signal.impact?.toLowerCase() || 'low'}`}>
                  {signal.impact}
                </span>
              </motion.div>
            ))}
            {recentSignals.length === 0 && !loading && (
              <div style={{ opacity: 0.5, textAlign: 'center', padding: '40px 0', fontSize: '14px' }}>
                No recent signals detected yet.
              </div>
            )}
            {loading && (
              <div style={{ opacity: 0.5, textAlign: 'center', padding: '40px 0', fontSize: '14px' }}>
                Syncing signals...
              </div>
            )}
          </div>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
          <div className="glass-card">
            <h3 style={{ marginBottom: '20px', fontSize: '18px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Megaphone size={18} style={{ color: 'hsl(var(--primary))' }} />
              Quick Actions
            </h3>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              <Link to="/ads" className="btn-primary" style={{ justifyContent: 'center', textDecoration: 'none' }}>
                <Megaphone size={16} />
                <span>View Ad Intelligence</span>
              </Link>
              <Link to="/competitors" className="btn-secondary" style={{ justifyContent: 'center', textDecoration: 'none' }}>
                <Users size={16} />
                <span>Manage Competitors</span>
              </Link>
            </div>
          </div>

          <div className="glass-card" style={{ background: 'hsla(var(--primary), 0.05)', border: '1px solid hsla(var(--primary), 0.15)' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '12px' }}>
              <div style={{ padding: '8px', borderRadius: '10px', background: 'hsla(var(--primary), 0.15)' }}>
                <Sparkles size={16} style={{ color: 'hsl(var(--primary))' }} />
              </div>
              <h4 style={{ fontSize: '14px', fontWeight: 700 }}>Intelligence Status</h4>
            </div>
            <p style={{ fontSize: '13px', color: 'hsl(var(--text-dim))', lineHeight: '1.6' }}>
              All monitoring pipelines are active. Meta Ad Library integration is live and collecting data.
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}
