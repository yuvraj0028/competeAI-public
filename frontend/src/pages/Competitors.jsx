import React, { useEffect, useState } from 'react'
import ReactDOM from 'react-dom'
import { useNavigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { Globe, Trash2, Plus, Monitor, ChevronRight, Check, AlertCircle } from 'lucide-react'
import { CompetitorService } from '../services/api'
import { StatusModal } from '../components/common/StatusModal'

export const Competitors = () => {
  const navigate = useNavigate()
  const [competitors, setCompetitors] = useState([])
  const [loading, setLoading] = useState(true)
  const [showAddModal, setShowAddModal] = useState(false)
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [statusModal, setStatusModal] = useState({ isOpen: false, type: 'success', title: '', message: '', onConfirm: null })
  const [newComp, setNewComp] = useState({ name: '', domain: '' })
  const [toast, setToast] = useState(null)
  const [showInactive, setShowInactive] = useState(false)

  const showToast = (message, type = 'error') => {
    setToast({ message, type })
    setTimeout(() => setToast(null), 4000)
  }

  const fetchCompetitors = async () => {
    setLoading(true)
    try {
      const data = await CompetitorService.list(showInactive)
      setCompetitors(data.results || data)
    } catch (err) {
      console.error('Failed to fetch competitors', err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchCompetitors()
  }, [showInactive])

  const [reactivating, setReactivating] = useState({})

  const handleReactivate = async (id) => {
    if (reactivating[id]) return;
    setReactivating(prev => ({ ...prev, [id]: true }))
    try {
      await CompetitorService.reactivate(id)
      showToast('Competitor reactivated.', 'success')
      fetchCompetitors()
    } catch (err) {
      showToast('Reactivation failed.')
    } finally {
      setReactivating(prev => ({ ...prev, [id]: false }))
    }
  }

  const handleAdd = async (e) => {
    e.preventDefault()
    setIsSubmitting(true)
    try {
      await CompetitorService.create(newComp)
      setNewComp({ name: '', domain: '' })
      setShowAddModal(false)
      fetchCompetitors()
      showToast(`${newComp.name} added to landscape.`, 'success')
    } catch (err) {
      const msg = err.response?.data?.detail || err.response?.data?.error || 'Error adding competitor. Please check domain format.';
      setStatusModal({
        isOpen: true,
        type: 'error',
        title: 'Application Error',
        message: msg,
        onConfirm: () => setStatusModal({ isOpen: false })
      })
    } finally {
      setIsSubmitting(false)
    }
  }

  const handleDelete = async (id) => {
    setStatusModal({
      isOpen: true,
      type: 'confirm',
      title: 'Deactivate Competitor?',
      message: 'This will pause all active monitoring and intelligence gathering for this competitor. You can reactivate them later by adding their domain again.',
      confirmLabel: 'Deactivate',
      loading: false,
      onConfirm: async () => {
        setStatusModal(prev => ({ ...prev, loading: true }))
        try {
          await CompetitorService.delete(id)
          fetchCompetitors()
          setStatusModal({ isOpen: false })
        } catch (err) {
          setStatusModal({ 
            isOpen: true, 
            type: 'error', 
            title: 'Delete Failed', 
            message: 'An error occurred while trying to delete the competitor.',
            onConfirm: () => setStatusModal({ isOpen: false })
          })
        }
      },
      onCancel: () => setStatusModal({ isOpen: false })
    })
  }

  return (
    <>
      <StatusModal 
        {...statusModal} 
        onConfirm={statusModal.onConfirm} 
        onCancel={statusModal.onCancel} 
      />

      {/* Add Modal */}
      <AnimatePresence>
        {showAddModal && (
          <div style={{ 
            position: 'fixed', 
            top: 0, left: 0, right: 0, bottom: 0, 
            background: 'rgba(0,0,0,0.85)', 
            backdropFilter: 'blur(12px)', 
            display: 'flex', 
            alignItems: 'center', 
            justifyContent: 'center', 
            zIndex: 9999, 
            padding: '24px' 
          }}>
            <motion.div 
              className="glass-card" 
              initial={{ opacity: 0, y: 20, scale: 0.95 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: 20, scale: 0.95 }}
              style={{ width: '100%', maxWidth: '440px', padding: '40px', position: 'relative' }}
            >
              <h2 style={{ fontSize: '24px', marginBottom: '8px' }}>Target Configuration</h2>
              <p style={{ color: 'hsl(var(--text-dim))', fontSize: '14px', marginBottom: '32px' }}>Enter the details of the entity you wish to monitor.</p>
              
              <form onSubmit={handleAdd} style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
                <div className="input-group">
                   <label style={{ display: 'block', fontSize: '12px', opacity: 0.6, marginBottom: '8px', fontWeight: 600 }}>COMPANY NAME</label>
                   <input 
                    type="text" 
                    required 
                    className="glass-card" 
                    placeholder="e.g. Acme Corp"
                    style={{ width: '100%', padding: '12px', borderRadius: '12px', background: 'hsla(0, 0%, 100%, 0.03)', border: '1px solid var(--glass-border)', color: 'white' }}
                    value={newComp.name}
                    onChange={e => setNewComp({...newComp, name: e.target.value})}
                   />
                </div>
                <div className="input-group">
                   <label style={{ display: 'block', fontSize: '12px', opacity: 0.6, marginBottom: '8px', fontWeight: 600 }}>ROOT DOMAIN</label>
                   <input 
                    type="text" 
                    required 
                    placeholder="e.g. acme.com"
                    className="glass-card" 
                    style={{ width: '100%', padding: '12px', borderRadius: '12px', background: 'hsla(0, 0%, 100%, 0.03)', border: '1px solid var(--glass-border)', color: 'white' }}
                    value={newComp.domain}
                    onChange={e => setNewComp({...newComp, domain: e.target.value})}
                   />
                </div>
                <div style={{ display: 'flex', gap: '12px', marginTop: '12px' }}>
                  <button type="button" className="nav-link" style={{ flex: 1, justifyContent: 'center', border: 'none', background: 'hsla(0, 0%, 100%, 0.05)', cursor: 'pointer' }} onClick={() => setShowAddModal(false)} disabled={isSubmitting}>Cancel</button>
                  <button type="submit" className="btn-primary" style={{ flex: 1, justifyContent: 'center', opacity: isSubmitting ? 0.7 : 1, cursor: isSubmitting ? 'not-allowed' : 'pointer' }} disabled={isSubmitting}>
                    {isSubmitting ? 'Establishing...' : 'Establish Feed'}
                  </button>
                </div>
              </form>
            </motion.div>
          </div>
        )}
      </AnimatePresence>

      <div className="animate-fade-in">
        <header className="competitors-header" style={{ marginBottom: '32px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div>
            <h1 style={{ fontSize: '32px' }}>Competitor <span className="text-gradient">Landscape</span></h1>
            <div style={{ display: 'flex', alignItems: 'center', gap: '16px', marginTop: '8px' }}>
               <p style={{ color: 'hsl(var(--text-dim))' }}>Entities currently being monitored for strategic shifts.</p>
               <div className="competitors-toggle" style={{ display: 'flex', alignItems: 'center', gap: '8px', borderLeft: '1px solid var(--glass-border)', paddingLeft: '16px' }}>
                  <span style={{ fontSize: '12px', color: showInactive ? 'white' : 'hsl(var(--text-dim))' }}>Show Inactive</span>
                  <div 
                    onClick={() => setShowInactive(!showInactive)}
                    style={{ 
                      width: '36px', height: '20px', borderRadius: '10px', 
                      background: showInactive ? 'hsl(var(--primary))' : 'hsla(0, 0%, 100%, 0.1)', 
                      padding: '3px', cursor: 'pointer', transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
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
          </div>
          <button className="btn-primary" onClick={() => setShowAddModal(true)}>
            <Plus size={20} />
            <span>Add Competitor</span>
          </button>
        </header>

        {loading ? (
          <div style={{ textAlign: 'center', padding: '100px', color: 'hsl(var(--text-dim))' }}>
            <motion.div animate={{ scale: [1, 1.2, 1] }} transition={{ repeat: Infinity }}>
              <Monitor size={48} />
            </motion.div>
            <p style={{ marginTop: '16px' }}>Syncing landscape...</p>
          </div>
        ) : (
          <div className="competitors-grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))', gap: '24px' }}>
            {competitors.map((comp, i) => (
              <motion.div 
                key={comp.id}
                className="glass-card"
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: i * 0.05 }}
                onClick={() => navigate(`/competitors/${comp.id}`)}
                style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '20px', cursor: 'pointer' }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                  <div style={{ 
                    width: '48px', 
                    height: '48px', 
                    borderRadius: '12px', 
                    background: 'hsla(var(--primary), 0.1)', 
                    display: 'flex', 
                    alignItems: 'center', 
                    justifyContent: 'center', 
                    color: 'hsl(var(--primary))' 
                  }}>
                    <Monitor size={24} />
                  </div>
                  <button 
                    onClick={(e) => { e.stopPropagation(); handleDelete(comp.id); }}
                    className="nav-link"
                    style={{ padding: '8px', minWidth: 'auto', background: 'none', border: 'none', color: 'hsl(var(--danger))', cursor: 'pointer', opacity: 0.4 }}
                  >
                    <Trash2 size={18} />
                  </button>
                </div>

                <div>
                  <h3 style={{ fontSize: '20px', marginBottom: '4px' }}>{comp.name}</h3>
                  <a 
                    href={/^https?:\/\//i.test(comp.domain) ? comp.domain : `https://${comp.domain}`} 
                    target="_blank" 
                    rel="noopener noreferrer"
                    onClick={(e) => e.stopPropagation()}
                    style={{ 
                      display: 'flex', alignItems: 'center', gap: '6px', opacity: 0.6, fontSize: '14px',
                      color: 'white', textDecoration: 'none', transition: 'all 0.2s', width: 'fit-content', cursor: 'pointer'
                    }}
                    onMouseEnter={e => { e.currentTarget.style.color = 'hsl(var(--primary))'; e.currentTarget.style.textDecoration = 'underline'; e.currentTarget.style.opacity = 1 }}
                    onMouseLeave={e => { e.currentTarget.style.color = 'white'; e.currentTarget.style.textDecoration = 'none'; e.currentTarget.style.opacity = 0.6 }}
                  >
                    <Globe size={14} />
                    <span>{comp.domain}</span>
                  </a>
                </div>

                <div style={{ display: 'flex', gap: '8px', marginTop: 'auto', alignItems: 'center' }}>
                   {comp.is_active ? (
                     <>
                       <span className="glass-card" style={{ padding: '4px 10px', fontSize: '11px', borderRadius: '20px', background: 'hsla(var(--success), 0.1)', color: 'hsl(var(--success))', fontWeight: 600, border: '1px solid hsla(var(--success), 0.2)' }}>ACTIVE</span>
                       <span className="glass-card" style={{ padding: '4px 10px', fontSize: '11px', borderRadius: '20px', opacity: 0.6, border: '1px solid var(--glass-border)' }}>MONITORING</span>
                       <ChevronRight size={16} style={{ marginLeft: 'auto', opacity: 0.3 }} />
                     </>
                   ) : (
                     <>
                       <span className="glass-card" style={{ padding: '4px 10px', fontSize: '11px', borderRadius: '20px', background: 'hsla(0, 0%, 100%, 0.05)', color: 'hsl(var(--text-dim))', fontWeight: 600, border: '1px solid var(--glass-border)' }}>INACTIVE</span>
                       <button 
                        onClick={(e) => { e.stopPropagation(); handleReactivate(comp.id); }}
                        disabled={reactivating[comp.id]}
                        className="btn-primary"
                        style={{ padding: '4px 12px', fontSize: '11px', marginLeft: 'auto', background: 'hsla(var(--primary), 0.1)', border: '1px solid hsla(var(--primary), 0.2)', color: 'hsl(var(--primary))', opacity: reactivating[comp.id] ? 0.6 : 1, cursor: reactivating[comp.id] ? 'not-allowed' : 'pointer' }}
                       >
                         {reactivating[comp.id] ? 'Reactivating...' : 'Reactivate'}
                       </button>
                     </>
                   )}
                </div>
              </motion.div>
            ))}
            
            {competitors.length === 0 && (
              <div className="glass-card competitors-empty" style={{ gridColumn: '1 / -1', textAlign: 'center', padding: '100px', color: 'hsl(var(--text-dim))' }}>
                Your landscape is empty. Add your first competitor to start tracking.
              </div>
            )}
          </div>
        )}
      </div>

      {/* Toast Notifications */}
      {ReactDOM.createPortal(
        <AnimatePresence>
          {toast && (
            <motion.div
              layout
              initial={{ opacity: 0, x: 50 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: 20, scale: 0.95 }}
              className="toast-item"
              style={{
                '--accent-color': toast.type === 'success' ? 'hsl(var(--success))' : 'hsl(var(--danger))',
                position: 'fixed',
                top: 'calc(var(--nav-height) + 16px)',
                right: '32px',
                zIndex: 10000
              }}
            >
              <div style={{ 
                display: 'flex', alignItems: 'center', justifyContent: 'center', 
                background: toast.type === 'success' ? 'hsla(var(--success), 0.1)' : 'hsla(var(--danger), 0.1)', 
                color: toast.type === 'success' ? 'hsl(var(--success))' : 'hsl(var(--danger))', 
                width: '32px', height: '32px', borderRadius: '8px' 
              }}>
                {toast.type === 'success' ? <Check size={18} strokeWidth={2.5} /> : <AlertCircle size={18} strokeWidth={2.5} />}
              </div>
              <div style={{ flex: 1 }}>
                <div style={{ fontSize: '14px', fontWeight: 600 }}>{toast.type === 'success' ? 'Action Successful' : 'System Alert'}</div>
                <div style={{ fontSize: '13px', color: 'hsl(var(--text-dim))', marginTop: '2px' }}>{toast.message}</div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>,
        document.body
      )}
    </>
  )
}
