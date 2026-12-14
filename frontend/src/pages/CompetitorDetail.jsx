import React, { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { ArrowLeft, Plus, Link2, Zap, Trash2, Clock, AlertCircle, CheckCircle2, Loader2, Globe, ChevronDown } from 'lucide-react'
import { CompetitorService, MonitoredURLService } from '../services/api'
import { StatusModal } from '../components/common/StatusModal'
import DiscoveryWizard from '../components/discovery/DiscoveryWizard'
import { PredictionPanel } from '../components/predictions/PredictionPanel'

const PAGE_TYPES = [
  { value: 'homepage', label: 'Homepage' },
  { value: 'pricing', label: 'Pricing' },
  { value: 'features', label: 'Features' },
  { value: 'blog', label: 'Blog' },
  { value: 'careers', label: 'Careers' },
  { value: 'changelog', label: 'Changelog' },
  { value: 'other', label: 'Other' },
]

const STATUS_STYLES = {
  healthy: { bg: 'hsla(var(--success), 0.1)', color: 'hsl(var(--success))', border: 'hsla(var(--success), 0.2)', label: 'HEALTHY' },
  failing: { bg: 'hsla(var(--danger), 0.1)', color: 'hsl(var(--danger))', border: 'hsla(var(--danger), 0.2)', label: 'FAILING' },
  paused: { bg: 'hsla(var(--warning), 0.1)', color: 'hsl(var(--warning))', border: 'hsla(var(--warning), 0.2)', label: 'PAUSED' },
}

export const CompetitorDetail = () => {
  const { id } = useParams()
  const navigate = useNavigate()
  const [competitor, setCompetitor] = useState(null)
  const [urls, setUrls] = useState([])
  const [loading, setLoading] = useState(true)
  const [showAddForm, setShowAddForm] = useState(false)
  const [showDiscoveryWizard, setShowDiscoveryWizard] = useState(false)
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [statusModal, setStatusModal] = useState({ isOpen: false, type: 'success', title: '', message: '', onConfirm: null })
  const [scraping, setScraping] = useState({})
  const [formData, setFormData] = useState({
    monitoring_frequency_hours: 360,
    requires_javascript: false,
  })
  const [showInactive, setShowInactive] = useState(false)

  const fetchData = async () => {
    setLoading(true)
    try {
      const [comp, urlList] = await Promise.all([
        CompetitorService.get(id),
        MonitoredURLService.list(id, showInactive),
      ])
      setCompetitor(comp)
      setUrls(urlList.results || urlList)
    } catch (err) {
      console.error('Failed to fetch competitor details', err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchData()
  }, [id, showInactive])

  const [reactivating, setReactivating] = useState({})

  const handleReactivateUrl = async (urlId) => {
    if (reactivating[urlId]) return
    setReactivating(prev => ({ ...prev, [urlId]: true }))
    try {
      await MonitoredURLService.reactivate(id, urlId)
      fetchData()
      setStatusModal({
        isOpen: true,
        type: 'success',
        title: 'Endpoint Reactivated',
        message: 'Monitoring tasks have been resumed for this URL.',
        onConfirm: () => setStatusModal({ isOpen: false })
      })
    } catch (err) {
      showToast('Reactivation failed.')
    } finally {
      setReactivating(prev => ({ ...prev, [urlId]: false }))
    }
  }

  const showToast = (message) => {
     // Fallback if toast not fully implemented
     console.log(message)
  }

  const handleAddUrl = async (e) => {
    e.preventDefault()
    setIsSubmitting(true)
    try {
      await MonitoredURLService.create(id, formData)
      setFormData({ url: '', label: '', page_type: 'other', monitoring_frequency_hours: 360, requires_javascript: false })
      setShowAddForm(false)
      fetchData()
    } catch (err) {
      const msg = err.response?.data?.error || err.response?.data?.detail || 'Failed to add URL.'
      setStatusModal({
        isOpen: true,
        type: 'error',
        title: 'Configuration Error',
        message: msg,
        onConfirm: () => setStatusModal({ isOpen: false })
      })
    } finally {
      setIsSubmitting(false)
    }
  }

  const handleDelete = async (urlId) => {
    setStatusModal({
      isOpen: true,
      type: 'confirm',
      title: 'Stop Monitoring?',
      message: 'This will remove the endpoint and all its historical scraping data. You can re-add it later, but history will be lost.',
      confirmLabel: 'Remove URL',
      loading: false,
      onConfirm: async () => {
        setStatusModal(prev => ({ ...prev, loading: true }))
        try {
          await MonitoredURLService.delete(id, urlId)
          fetchData()
          setStatusModal({ isOpen: false })
        } catch (err) {
          setStatusModal({
            isOpen: true,
            type: 'error',
            title: 'Action Failed',
            message: 'Could not remove the monitored URL.',
            onConfirm: () => setStatusModal({ isOpen: false })
          })
        }
      },
      onCancel: () => setStatusModal({ isOpen: false })
    })
  }

  const handleScrape = async (urlId) => {
    setScraping(prev => ({ ...prev, [urlId]: true }))
    try {
      await MonitoredURLService.triggerScrape(id, urlId)
    } catch (err) {
      console.error('Scrape trigger failed', err)
    } finally {
      setTimeout(() => setScraping(prev => ({ ...prev, [urlId]: false })), 2000)
    }
  }

  const formatTime = (dateStr) => {
    if (!dateStr) return 'Never'
    const d = new Date(dateStr)
    return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })
  }

  if (loading) {
    return (
      <div className="animate-fade-in" style={{ textAlign: 'center', padding: '100px', color: 'hsl(var(--text-dim))' }}>
        <motion.div animate={{ rotate: 360 }} transition={{ repeat: Infinity, duration: 1, ease: 'linear' }}>
          <Loader2 size={48} />
        </motion.div>
        <p style={{ marginTop: '16px' }}>Loading target profile...</p>
      </div>
    )
  }

  if (!competitor) {
    return (
      <div className="animate-fade-in" style={{ textAlign: 'center', padding: '100px', color: 'hsl(var(--text-dim))' }}>
        <AlertCircle size={48} />
        <p style={{ marginTop: '16px' }}>Competitor not found.</p>
        <button className="btn-primary" style={{ marginTop: '24px' }} onClick={() => navigate('/competitors')}>
          <ArrowLeft size={18} /> Back to Landscape
        </button>
      </div>
    )
  }

  return (
    <>
      <StatusModal 
        {...statusModal} 
        onConfirm={statusModal.onConfirm} 
        onCancel={statusModal.onCancel} 
      />

      <DiscoveryWizard
        competitor={competitor}
        isOpen={showDiscoveryWizard}
        onClose={() => setShowDiscoveryWizard(false)}
        onSuccess={() => {
          setShowDiscoveryWizard(false)
          fetchData()
        }}
      />

      {/* Add URL Modal */}
      <AnimatePresence>
        {showAddForm && (
          <div style={{
            position: 'fixed', 
            top: 0, 
            left: 0, 
            right: 0, 
            bottom: 0,
            background: 'rgba(0,0,0,0.85)',
            backdropFilter: 'blur(12px)', 
            display: 'flex', 
            alignItems: 'center',
            justifyContent: 'center', 
            zIndex: 9999, 
            padding: '24px',
          }}>
            <motion.div
              className="glass-card"
              initial={{ opacity: 0, y: 20, scale: 0.95 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: 20, scale: 0.95 }}
              style={{ 
                width: '100%', 
                maxWidth: '520px', 
                padding: '40px',
                position: 'relative'
              }}
            >
              <h2 style={{ fontSize: '24px', marginBottom: '8px' }}>Add Monitoring Endpoint</h2>
              <p style={{ color: 'hsl(var(--text-dim))', fontSize: '14px', marginBottom: '32px' }}>
                Configure a URL to monitor for competitive intelligence.
              </p>

              <form onSubmit={handleAddUrl} style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
                {/* URL */}
                <div>
                  <label style={{ display: 'block', fontSize: '12px', opacity: 0.6, marginBottom: '8px', fontWeight: 600 }}>TARGET URL</label>
                  <input
                    type="url" required
                    placeholder="https://competitor.com/pricing"
                    style={{
                      width: '100%', padding: '12px', borderRadius: '12px',
                      background: 'hsla(0,0%,100%,0.03)', border: '1px solid var(--glass-border)',
                      color: 'white', fontSize: '14px', fontFamily: 'inherit', outline: 'none',
                    }}
                    value={formData.url}
                    onChange={e => setFormData({ ...formData, url: e.target.value })}
                    onFocus={e => e.target.style.borderColor = 'hsla(var(--primary), 0.5)'}
                    onBlur={e => e.target.style.borderColor = 'var(--glass-border)'}
                  />
                </div>

                {/* Label */}
                <div>
                  <label style={{ display: 'block', fontSize: '12px', opacity: 0.6, marginBottom: '8px', fontWeight: 600 }}>LABEL</label>
                  <input
                    type="text" required
                    placeholder="e.g. Pricing Page"
                    style={{
                      width: '100%', padding: '12px', borderRadius: '12px',
                      background: 'hsla(0,0%,100%,0.03)', border: '1px solid var(--glass-border)',
                      color: 'white', fontSize: '14px', fontFamily: 'inherit', outline: 'none',
                    }}
                    value={formData.label}
                    onChange={e => setFormData({ ...formData, label: e.target.value })}
                    onFocus={e => e.target.style.borderColor = 'hsla(var(--primary), 0.5)'}
                    onBlur={e => e.target.style.borderColor = 'var(--glass-border)'}
                  />
                </div>

                {/* Page Type */}
                <div>
                  <label style={{ display: 'block', fontSize: '12px', opacity: 0.6, marginBottom: '8px', fontWeight: 600 }}>PAGE TYPE</label>
                  <select
                    className="glass-select"
                    style={{ width: '100%' }}
                    value={formData.page_type}
                    onChange={e => setFormData({ ...formData, page_type: e.target.value })}
                  >
                    {PAGE_TYPES.map(pt => (
                      <option key={pt.value} value={pt.value}>{pt.label}</option>
                    ))}
                  </select>
                </div>

                {/* JS Required Toggle */}
                <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                  <button
                    type="button"
                    onClick={() => setFormData({ ...formData, requires_javascript: !formData.requires_javascript })}
                    style={{
                      width: '44px', height: '24px', borderRadius: '12px',
                      background: formData.requires_javascript ? 'hsl(var(--primary))' : 'hsla(0,0%,100%,0.1)',
                      border: 'none', cursor: 'pointer', position: 'relative',
                      transition: 'background 0.2s',
                    }}
                  >
                    <div style={{
                      width: '18px', height: '18px', borderRadius: '50%',
                      background: 'white', position: 'absolute', top: '3px',
                      left: formData.requires_javascript ? '23px' : '3px',
                      transition: 'left 0.2s',
                    }} />
                  </button>
                  <span style={{ fontSize: '14px', color: 'hsl(var(--text-dim))' }}>Requires JavaScript rendering</span>
                </div>

                {/* Buttons */}
                <div style={{ display: 'flex', gap: '12px', marginTop: '12px' }}>
                  <button
                    type="button"
                    onClick={() => setShowAddForm(false)}
                    disabled={isSubmitting}
                    style={{
                      flex: 1, padding: '12px', borderRadius: '12px',
                      background: 'hsla(0,0%,100%,0.05)', border: '1px solid var(--glass-border)',
                      color: 'hsl(var(--text-dim))', cursor: isSubmitting ? 'not-allowed' : 'pointer', fontFamily: 'inherit',
                      fontSize: '14px', fontWeight: 600, opacity: isSubmitting ? 0.7 : 1,
                    }}
                  >
                    Cancel
                  </button>
                  <button type="submit" className="btn-primary" style={{ flex: 1, justifyContent: 'center', opacity: isSubmitting ? 0.7 : 1, cursor: isSubmitting ? 'not-allowed' : 'pointer' }} disabled={isSubmitting}>
                    {isSubmitting ? 'Starting...' : 'Start Monitoring'}
                  </button>
                </div>
              </form>
            </motion.div>
          </div>
        )}
      </AnimatePresence>

      <div className="animate-fade-in">
        {/* Header */}
        <header className="competitor-detail-header" style={{ marginBottom: '32px', display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '16px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
            <button
              onClick={() => navigate('/competitors')}
              style={{
                width: '40px', height: '40px', borderRadius: '12px',
                background: 'hsla(0,0%,100%,0.05)', border: '1px solid var(--glass-border)',
                color: 'hsl(var(--text-dim))', cursor: 'pointer',
                display: 'flex', alignItems: 'center', justifyContent: 'center',
                transition: 'all 0.2s',
              }}
              onMouseEnter={e => { e.currentTarget.style.color = 'white'; e.currentTarget.style.borderColor = 'hsla(var(--primary), 0.4)' }}
              onMouseLeave={e => { e.currentTarget.style.color = 'hsl(var(--text-dim))'; e.currentTarget.style.borderColor = 'var(--glass-border)' }}
            >
              <ArrowLeft size={20} />
            </button>
            <div>
              <h1 style={{ fontSize: '28px' }}>{competitor.name}</h1>
              <a 
                href={/^https?:\/\//i.test(competitor.domain) ? competitor.domain : `https://${competitor.domain}`} 
                target="_blank" 
                rel="noopener noreferrer"
                style={{ 
                  display: 'flex', alignItems: 'center', gap: '6px', color: 'hsl(var(--text-dim))', 
                  fontSize: '14px', marginTop: '4px', textDecoration: 'none', transition: 'color 0.2s',
                  cursor: 'pointer', width: 'fit-content'
                }}
                onMouseEnter={e => { e.currentTarget.style.color = 'hsl(var(--primary))'; e.currentTarget.style.textDecoration = 'underline'; }}
                onMouseLeave={e => { e.currentTarget.style.color = 'hsl(var(--text-dim))'; e.currentTarget.style.textDecoration = 'none'; }}
              >
                <Globe size={14} />
                <span>{competitor.domain}</span>
              </a>
            </div>
          </div>
          <div className="competitor-detail-actions" style={{ display: 'flex', gap: '12px' }}>
            <button 
              className="btn-primary" 
              style={{ background: 'hsla(var(--secondary), 0.1)', color: 'hsl(var(--secondary))', border: '1px solid hsla(var(--secondary), 0.3)' }}
              onClick={() => setShowDiscoveryWizard(true)}
            >
              <Globe size={18} />
              <span>Auto-Discover URLs</span>
            </button>
            <button className="btn-primary" onClick={() => setShowAddForm(true)}>
              <Plus size={20} />
              <span>Manual Add</span>
            </button>
          </div>
        </header>

        {/* Stats Bar */}
        <div className="competitor-detail-stats" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', gap: '16px', marginBottom: '32px' }}>
          {[
            { label: 'Total Endpoints', value: urls.length, icon: <Link2 size={20} /> },
            { label: 'Healthy', value: urls.filter(u => u.scrape_status === 'healthy').length, icon: <CheckCircle2 size={20} />, color: '--success' },
            { label: 'Failing', value: urls.filter(u => u.scrape_status === 'failing').length, icon: <AlertCircle size={20} />, color: '--danger' },
          ].map((stat, i) => (
            <motion.div
              key={i}
              className="glass-card"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.08 }}
              style={{ padding: '20px', display: 'flex', alignItems: 'center', gap: '16px' }}
            >
              <div style={{
                width: '44px', height: '44px', borderRadius: '12px',
                background: stat.color ? `hsla(var(${stat.color}), 0.1)` : 'hsla(var(--primary), 0.1)',
                display: 'flex', alignItems: 'center', justifyContent: 'center',
                color: stat.color ? `hsl(var(${stat.color}))` : 'hsl(var(--primary))',
              }}>
                {stat.icon}
              </div>
              <div>
                <div style={{ fontSize: '24px', fontWeight: 700 }}>{stat.value}</div>
                <div style={{ fontSize: '12px', color: 'hsl(var(--text-dim))', fontWeight: 600, letterSpacing: '0.05em' }}>{stat.label.toUpperCase()}</div>
              </div>
            </motion.div>
          ))}
        </div>

        {/* Crystal Ball */}
        <div style={{ marginBottom: '32px' }}>
          <PredictionPanel competitorId={parseInt(id)} />
        </div>

        {/* URL List Header with Toggle */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
           <h2 style={{ fontSize: '18px', fontWeight: 600 }}>Monitoring Endpoints</h2>
           <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <span style={{ fontSize: '12px', color: showInactive ? 'white' : 'hsl(var(--text-dim))' }}>Show Inactive</span>
              <div 
                onClick={() => setShowInactive(!showInactive)}
                style={{ 
                  width: '36px', height: '20px', borderRadius: '10px', 
                  background: showInactive ? 'hsl(var(--primary))' : 'hsla(0, 0%, 100%, 0.1)', 
                  padding: '3px', cursor: 'pointer', transition: 'all 0.3s',
                  display: 'flex', alignItems: 'center', position: 'relative'
                }}
              >
                <motion.div 
                  animate={{ x: showInactive ? 16 : 0 }}
                  style={{ width: '14px', height: '14px', borderRadius: '50%', background: 'white' }} 
                />
              </div>
           </div>
        </div>

        {/* URL List */}
        {urls.length === 0 ? (
          <div className="glass-card" style={{ textAlign: 'center', padding: '80px 40px', color: 'hsl(var(--text-dim))' }}>
            <Link2 size={48} style={{ opacity: 0.3, marginBottom: '16px' }} />
            <h3 style={{ fontSize: '18px', color: 'hsl(var(--text-main))', marginBottom: '8px' }}>No endpoints configured</h3>
            <p style={{ fontSize: '14px', maxWidth: '400px', margin: '0 auto 24px' }}>
              Add URLs to monitor for this competitor. We'll track changes and surface competitive signals.
            </p>
            <div style={{ display: 'flex', justifyContent: 'center', gap: '12px' }}>
              <button 
                className="btn-primary" 
                style={{ background: 'hsla(var(--secondary), 0.1)', color: 'hsl(var(--secondary))', border: '1px solid hsla(var(--secondary), 0.3)' }}
                onClick={() => setShowDiscoveryWizard(true)}
              >
                <Globe size={18} /> Auto-Discover URLs
              </button>
              <button className="btn-primary" onClick={() => setShowAddForm(true)}>
                <Plus size={18} /> Manual Add
              </button>
            </div>
          </div>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            {urls.map((url, i) => {
              const statusStyle = STATUS_STYLES[url.scrape_status] || STATUS_STYLES.healthy
              return (
                <motion.div
                  key={url.id}
                  className="glass-card monitored-url-item"
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: i * 0.04 }}
                  style={{ padding: '20px 24px' }}
                >
                  <div className="monitored-url-body" style={{ display: 'flex', alignItems: 'center', gap: '16px', flex: 1 }}>
                    {/* Icon */}
                    <div className="monitored-url-icon" style={{
                      width: '40px', height: '40px', borderRadius: '10px',
                      background: 'hsla(var(--secondary), 0.1)',
                      display: 'flex', alignItems: 'center', justifyContent: 'center',
                      color: 'hsl(var(--secondary))', flexShrink: 0,
                    }}>
                      <Link2 size={18} />
                    </div>

                    {/* Info */}
                    <div className="monitored-url-info" style={{ flex: 1, minWidth: '200px' }}>
                      <div style={{ fontWeight: 600, fontSize: '15px', marginBottom: '4px' }}>{url.label}</div>
                      <a 
                        href={/^https?:\/\//i.test(url.url) ? url.url : `https://${url.url}`} 
                        target="_blank" 
                        rel="noopener noreferrer" 
                        style={{ 
                          fontSize: '13px', 
                          color: 'hsl(var(--text-dim))', 
                          wordBreak: 'break-all',
                          textDecoration: 'none',
                          transition: 'color 0.2s',
                          cursor: 'pointer'
                        }}
                        onMouseEnter={e => { e.currentTarget.style.color = 'hsl(var(--primary))'; e.currentTarget.style.textDecoration = 'underline'; }}
                        onMouseLeave={e => { e.currentTarget.style.color = 'hsl(var(--text-dim))'; e.currentTarget.style.textDecoration = 'none'; }}
                      >
                        {url.url}
                      </a>
                    </div>

                    {/* Badges */}
                    <div className="monitored-url-badges" style={{ display: 'flex', gap: '8px', alignItems: 'center', flexWrap: 'wrap' }}>
                      {url.is_active ? (
                        <span style={{
                          padding: '4px 10px', fontSize: '11px', borderRadius: '20px',
                          background: statusStyle.bg, color: statusStyle.color,
                          border: `1px solid ${statusStyle.border}`, fontWeight: 600,
                        }}>
                          {statusStyle.label}
                        </span>
                      ) : (
                        <span style={{
                          padding: '4px 10px', fontSize: '11px', borderRadius: '20px',
                          background: 'hsla(0, 0%, 100%, 0.05)', color: 'hsl(var(--text-dim))',
                          border: '1px solid var(--glass-border)', fontWeight: 600,
                        }}>
                          INACTIVE
                        </span>
                      )}
                      <span style={{
                        padding: '4px 10px', fontSize: '11px', borderRadius: '20px',
                        background: 'hsla(var(--primary), 0.1)', color: 'hsl(var(--primary))',
                        border: '1px solid hsla(var(--primary), 0.2)', fontWeight: 600,
                      }}>
                        {PAGE_TYPES.find(p => p.value === url.page_type)?.label || url.page_type}
                      </span>
                      {url.is_active && (
                        <span style={{
                          display: 'flex', alignItems: 'center', gap: '4px',
                          fontSize: '12px', color: 'hsl(var(--text-dim))',
                        }}>
                          <Clock size={12} />
                          {formatTime(url.last_scraped_at)}
                        </span>
                      )}
                    </div>
                  </div>

                  {/* Actions */}
                  <div className="monitored-url-actions" style={{ display: 'flex', gap: '8px', flexShrink: 0 }}>
                    {url.is_active ? (
                      <>
                        <button
                          onClick={() => handleScrape(url.id)}
                          disabled={scraping[url.id]}
                          title="Scrape Now"
                          style={{
                            width: '36px', height: '36px', borderRadius: '10px',
                            background: scraping[url.id] ? 'hsla(var(--success), 0.2)' : 'hsla(var(--secondary), 0.1)',
                            border: `1px solid ${scraping[url.id] ? 'hsla(var(--success), 0.3)' : 'hsla(var(--secondary), 0.2)'}`,
                            color: scraping[url.id] ? 'hsl(var(--success))' : 'hsl(var(--secondary))',
                            cursor: scraping[url.id] ? 'default' : 'pointer',
                            display: 'flex', alignItems: 'center', justifyContent: 'center',
                            transition: 'all 0.2s',
                          }}
                        >
                          {scraping[url.id] ? <CheckCircle2 size={16} /> : <Zap size={16} />}
                        </button>
                        <button
                          onClick={() => handleDelete(url.id)}
                          title="Remove"
                          style={{
                            width: '36px', height: '36px', borderRadius: '10px',
                            background: 'hsla(var(--danger), 0.05)',
                            border: '1px solid hsla(var(--danger), 0.15)',
                            color: 'hsl(var(--danger))', cursor: 'pointer',
                            display: 'flex', alignItems: 'center', justifyContent: 'center',
                            opacity: 0.5, transition: 'all 0.2s',
                          }}
                          onMouseEnter={e => e.currentTarget.style.opacity = '1'}
                          onMouseLeave={e => e.currentTarget.style.opacity = '0.5'}
                        >
                          <Trash2 size={16} />
                        </button>
                      </>
                    ) : (
                      <button 
                        onClick={() => handleReactivateUrl(url.id)}
                        disabled={reactivating[url.id]}
                        className="btn-primary"
                        style={{ padding: '8px 16px', fontSize: '12px', background: 'hsla(var(--primary), 0.1)', border: '1px solid hsla(var(--primary), 0.2)', color: 'hsl(var(--primary))', opacity: reactivating[url.id] ? 0.6 : 1, cursor: reactivating[url.id] ? 'not-allowed' : 'pointer' }}
                      >
                        {reactivating[url.id] ? 'Reactivating...' : 'Reactivate Monitoring'}
                      </button>
                    )}
                  </div>
                </motion.div>
              )
            })}
          </div>
        )}
      </div>
    </>
  )
}
