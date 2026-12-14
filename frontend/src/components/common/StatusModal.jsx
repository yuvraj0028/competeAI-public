import React from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { AlertCircle, CheckCircle2, HelpCircle, XCircle, Loader2 } from 'lucide-react'

/**
 * StatusModal - A premium, centered modal for confirmations, errors, and success messages.
 * 
 * @param {boolean} isOpen - Whether the modal is visible
 * @param {string} type - 'confirm' | 'error' | 'success' | 'loading'
 * @param {string} title - Main heading
 * @param {string} message - Detailed information
 * @param {function} onConfirm - Callback for 'OK' or 'Confirm'
 * @param {function} onCancel - Callback for 'Cancel' (only for confirm type)
 * @param {string} confirmLabel - Label for the primary button
 */
export const StatusModal = ({ 
  isOpen, 
  type = 'success', 
  title, 
  message, 
  onConfirm, 
  onCancel,
  confirmLabel = 'Continue',
  loading = false
}) => {
  const getIcon = () => {
    switch (type) {
      case 'confirm': return <HelpCircle size={40} style={{ color: 'hsl(var(--primary))' }} />;
      case 'error': return <XCircle size={40} style={{ color: 'hsl(var(--danger))' }} />;
      case 'loading': return <Loader2 size={40} className="animate-spin" style={{ color: 'hsl(var(--secondary))' }} />;
      default: return <CheckCircle2 size={40} style={{ color: 'hsl(var(--success))' }} />;
    }
  }

  const getOverlayBackground = () => {
    return 'rgba(0,0,0,0.85)';
  }

  return (
    <AnimatePresence>
      {isOpen && (
        <div style={{
          position: 'fixed',
          top: 0, 
          left: 0, 
          right: 0, 
          bottom: 0,
          background: getOverlayBackground(),
          backdropFilter: 'blur(12px)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 10000,
          padding: '24px',
        }}>
          <motion.div
            className="glass-card"
            initial={{ opacity: 0, scale: 0.9, y: 20 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.9, y: 20 }}
            style={{
              width: '100%',
              maxWidth: '400px',
              padding: '32px',
              textAlign: 'center',
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              gap: '20px',
              position: 'relative'
            }}
          >
            <div style={{
              width: '80px', height: '80px', borderRadius: '40px',
              background: 'hsla(0,0%,100%,0.03)',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              marginBottom: '8px'
            }}>
              {getIcon()}
            </div>

            <div>
              <h3 style={{ fontSize: '20px', fontWeight: 600, marginBottom: '8px' }}>{title}</h3>
              <p style={{ color: 'hsl(var(--text-dim))', fontSize: '14px', lineHeight: 1.6 }}>{message}</p>
            </div>

            <div style={{ display: 'flex', gap: '12px', width: '100%', marginTop: '12px' }}>
              {type === 'confirm' && (
                <button
                  onClick={onCancel}
                  disabled={loading}
                  style={{
                    flex: 1, padding: '12px', borderRadius: '12px',
                    background: 'hsla(0,0%,100%,0.05)', border: '1px solid var(--glass-border)',
                    color: 'hsl(var(--text-dim))', cursor: loading ? 'not-allowed' : 'pointer', fontFamily: 'inherit',
                    fontSize: '14px', fontWeight: 600, transition: 'all 0.2s',
                    opacity: loading ? 0.6 : 1
                  }}
                  onMouseEnter={e => !loading && (e.currentTarget.style.background = 'hsla(0,0%,100%,0.1)')}
                  onMouseLeave={e => !loading && (e.currentTarget.style.background = 'hsla(0,0%,100%,0.05)')}
                >
                  Cancel
                </button>
              )}
              <button
                onClick={onConfirm}
                disabled={loading}
                className={type === 'error' ? 'btn-primary' : 'btn-primary'}
                style={{
                  flex: 1, padding: '12px', borderRadius: '12px',
                  justifyContent: 'center',
                  background: type === 'confirm' ? 'hsl(var(--primary))' : 
                             type === 'error' ? 'hsl(var(--danger))' : 'hsl(var(--primary))',
                  border: 'none', color: 'white',
                  opacity: loading ? 0.6 : 1,
                  cursor: loading ? 'not-allowed' : 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px'
                }}
              >
                {loading && <Loader2 className="animate-spin" size={16} />}
                <span>{confirmLabel}</span>
              </button>
            </div>
          </motion.div>
        </div>
      )}
    </AnimatePresence>
  );
}
