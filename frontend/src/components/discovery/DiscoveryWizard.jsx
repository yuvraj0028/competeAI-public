import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Search,
  Check,
  X,
  Plus,
  Globe,
  Link2,
  AlertCircle,
  Loader2,
  Zap
} from 'lucide-react';
import { CompetitorService } from '../../services/api';

const PAGE_TYPE_COLORS = {
  homepage: { bg: 'hsla(var(--primary), 0.1)', border: 'hsla(var(--primary), 0.2)', text: 'hsl(var(--primary))' },
  pricing: { bg: 'hsla(var(--success), 0.1)', border: 'hsla(var(--success), 0.2)', text: 'hsl(var(--success))' },
  features: { bg: 'hsla(var(--secondary), 0.1)', border: 'hsla(var(--secondary), 0.2)', text: 'hsl(var(--secondary))' },
  blog: { bg: 'hsla(var(--warning), 0.1)', border: 'hsla(var(--warning), 0.2)', text: 'hsl(var(--warning))' },
  careers: { bg: 'hsla(330, 80%, 60%, 0.1)', border: 'hsla(330, 80%, 60%, 0.2)', text: 'hsl(330, 80%, 60%)' },
  changelog: { bg: 'hsla(25, 90%, 60%, 0.1)', border: 'hsla(25, 90%, 60%, 0.2)', text: 'hsl(25, 90%, 60%)' },
  other: { bg: 'hsla(0, 0%, 100%, 0.05)', border: 'var(--glass-border)', text: 'hsl(var(--text-dim))' },
};

const DiscoveryWizard = ({ competitor, isOpen, onClose, onSuccess }) => {
  const [step, setStep] = useState('initial'); // initial, discovering, selection, adding
  const [discoveredUrls, setDiscoveredUrls] = useState([]);
  const [selectedUrls, setSelectedUrls] = useState(new Set());
  const [error, setError] = useState(null);

  useEffect(() => {
    if (isOpen) {
      setStep('initial');
      setDiscoveredUrls([]);
      setSelectedUrls(new Set());
      setError(null);
    }
  }, [isOpen]);

  const handleStartDiscovery = async () => {
    setStep('discovering');
    setError(null);
    
    try {
      const data = await CompetitorService.discoverUrls(competitor.id);
      
      if (data.discovered_urls && data.discovered_urls.length > 0) {
        setDiscoveredUrls(data.discovered_urls);
        const initialSelection = new Set(
          data.discovered_urls.filter(u => u.confidence >= 0.7).map(u => u.url)
        );
        if (initialSelection.size === 0) {
          data.discovered_urls.slice(0, 3).forEach(u => initialSelection.add(u.url));
        }
        setSelectedUrls(initialSelection);
        setStep('selection');
      } else {
        setError("No URLs discovered. The site might block crawlers or have no sitemap.");
        setStep('initial');
      }
    } catch (err) {
      setError(err.response?.data?.error || "Failed to run discovery engine.");
      setStep('initial');
    }
  };

  const toggleSelection = (url) => {
    const newSelection = new Set(selectedUrls);
    if (newSelection.has(url)) newSelection.delete(url);
    else newSelection.add(url);
    setSelectedUrls(newSelection);
  };

  const handleBulkAdd = async () => {
    if (selectedUrls.size === 0) return;
    setStep('adding');
    setError(null);
    
    const payload = discoveredUrls
      .filter(u => selectedUrls.has(u.url))
      .map(u => ({ url: u.url, label: u.label, page_type: u.page_type }));
      
    try {
      await CompetitorService.bulkAddUrls(competitor.id, payload);
      onSuccess();
    } catch (err) {
      setError(err.response?.data?.error || "Failed to add selected URLs.");
      setStep('selection');
    }
  };

  if (!isOpen) return null;

  return (
    <AnimatePresence>
      <div className="discovery-modal" style={{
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
        zIndex: 10000,
        padding: '24px',
      }}>
        <motion.div
          className="glass-card discovery-modal-inner"
          initial={{ opacity: 0, scale: 0.95, y: 20 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          exit={{ opacity: 0, scale: 0.95, y: 20 }}
          style={{
            width: '100%',
            maxWidth: '800px',
            maxHeight: '85vh',
            display: 'flex',
            flexDirection: 'column',
            position: 'relative',
            overflow: 'hidden'
          }}
        >
          {/* Header */}
          <div className="discovery-modal-header" style={{ 
            padding: '24px 32px', 
            borderBottom: '1px solid var(--glass-border)', 
            display: 'flex', 
            justifyContent: 'space-between', 
            alignItems: 'center',
            background: 'hsla(0,0%,100%,0.02)'
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
              <div style={{
                width: '44px', height: '44px', borderRadius: '12px',
                background: 'hsla(var(--primary), 0.1)',
                display: 'flex', alignItems: 'center', justifyContent: 'center',
                color: 'hsl(var(--primary))', flexShrink: 0,
                border: '1px solid hsla(var(--primary), 0.2)'
              }}>
                <Globe size={20} />
              </div>
              <div>
                <h2 style={{ fontSize: '20px', fontWeight: 600, margin: 0, color: 'white', display: 'flex', alignItems: 'center', gap: '8px' }}>
                  Auto-Discovery Engine
                  {step === 'selection' && (
                    <span style={{ 
                      fontSize: '11px', padding: '2px 8px', borderRadius: '20px', 
                      background: 'hsla(var(--primary), 0.1)', color: 'hsl(var(--primary))', 
                      border: '1px solid hsla(var(--primary), 0.2)', fontWeight: 600
                    }}>AI POWERED</span>
                  )}
                </h2>
                 <p style={{ margin: '4px 0 0 0', fontSize: '13px', color: 'hsl(var(--text-dim))', display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <Search size={12} /> Targeting <a 
                    href={competitor?.domain ? (/^https?:\/\//i.test(competitor.domain) ? competitor.domain : `https://${competitor.domain}`) : ''} 
                    target="_blank" 
                    rel="noopener noreferrer" 
                    style={{ 
                      color: 'white', fontWeight: 600, textDecoration: 'none', transition: 'color 0.2s',
                      cursor: 'pointer'
                    }}
                    onMouseEnter={e => { e.currentTarget.style.color = 'hsl(var(--primary))'; e.currentTarget.style.textDecoration = 'underline'; }}
                    onMouseLeave={e => { e.currentTarget.style.color = 'white'; e.currentTarget.style.textDecoration = 'none'; }}
                  >{competitor?.domain}</a>
                </p>
              </div>
            </div>
            <button
              onClick={onClose}
              style={{
                width: '36px', height: '36px', borderRadius: '10px',
                background: 'transparent', border: 'none',
                color: 'hsl(var(--text-dim))', cursor: 'pointer',
                display: 'flex', alignItems: 'center', justifyContent: 'center',
                transition: 'all 0.2s',
              }}
              onMouseEnter={e => { e.currentTarget.style.color = 'white'; e.currentTarget.style.background = 'hsla(0,0%,100%,0.1)' }}
              onMouseLeave={e => { e.currentTarget.style.color = 'hsl(var(--text-dim))'; e.currentTarget.style.background = 'transparent' }}
            >
              <X size={20} />
            </button>
          </div>

          {/* Content Body */}
          <div className="discovery-modal-content" style={{ padding: '32px', overflowY: 'auto', flex: 1 }}>
            
            {error && (
              <motion.div 
                initial={{ opacity: 0, y: -10 }} animate={{ opacity: 1, y: 0 }} 
                style={{ 
                  marginBottom: '24px', padding: '16px', borderRadius: '12px', 
                  background: 'hsla(var(--danger), 0.1)', border: '1px solid hsla(var(--danger), 0.2)',
                  display: 'flex', alignItems: 'flex-start', gap: '12px', color: 'hsl(var(--danger))'
                }}
              >
                <AlertCircle size={18} style={{ marginTop: '2px', flexShrink: 0 }} />
                <p style={{ margin: 0, fontSize: '14px', lineHeight: 1.5 }}>{error}</p>
              </motion.div>
            )}

            {step === 'initial' && (
              <div style={{ textAlign: 'center', padding: '60px 20px' }}>
                <div style={{ 
                  width: '80px', height: '80px', borderRadius: '40px', 
                  background: 'hsla(var(--primary), 0.1)', border: '1px solid hsla(var(--primary), 0.2)',
                  display: 'flex', alignItems: 'center', justifyContent: 'center', 
                  margin: '0 auto 24px auto', color: 'hsl(var(--primary))'
                }}>
                  <Search size={36} />
                </div>
                <h3 style={{ fontSize: '24px', fontWeight: 600, color: 'white', marginBottom: '12px' }}>Zero-Effort Setup</h3>
                <p style={{ color: 'hsl(var(--text-dim))', fontSize: '15px', maxWidth: '480px', margin: '0 auto 32px', lineHeight: 1.6 }}>
                  Our intelligence engine will autonomously parse sitemaps, extract structural navigation, and classify the highest-value pages for monitoring.
                </p>
                <button
                  onClick={handleStartDiscovery}
                  className="btn-primary"
                  style={{ padding: '14px 28px', fontSize: '15px', display: 'inline-flex', alignItems: 'center', gap: '8px' }}
                >
                  <Search size={18} />
                  Initialize Discovery Scan
                </button>
              </div>
            )}

            {step === 'discovering' && (
              <div style={{ textAlign: 'center', padding: '80px 20px' }}>
                <div style={{ marginBottom: '24px', display: 'flex', justifyContent: 'center' }}>
                   <motion.div animate={{ rotate: 360 }} transition={{ repeat: Infinity, duration: 2, ease: 'linear' }}>
                     <Loader2 size={48} style={{ color: 'hsl(var(--primary))' }} />
                   </motion.div>
                </div>
                <h3 style={{ fontSize: '20px', fontWeight: 600, color: 'white', marginBottom: '12px' }}>Scanning Deep Structure</h3>
                <p style={{ color: 'hsl(var(--text-dim))', fontSize: '14px' }}>Analyzing paths and parsing navigation logic...</p>
              </div>
            )}

            {step === 'selection' && (
              <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
                <div className="discovery-controls" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', marginBottom: '20px' }}>
                  <div>
                    <h3 style={{ fontSize: '18px', fontWeight: 600, color: 'white', display: 'flex', alignItems: 'center', gap: '8px', margin: '0 0 4px 0' }}>
                      <Zap size={18} style={{ color: 'hsl(var(--warning))' }} /> Targets Acquired
                    </h3>
                    <p style={{ margin: 0, fontSize: '13px', color: 'hsl(var(--text-dim))' }}>Select the endpoints to feed into the monitoring pipeline.</p>
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                    <button 
                      onClick={() => setSelectedUrls(new Set(discoveredUrls.map(u => u.url)))}
                      style={{
                        background: 'transparent', border: 'none', color: 'hsl(var(--primary))', 
                        fontSize: '12px', fontWeight: 600, cursor: 'pointer', padding: 0,
                        transition: 'opacity 0.2s'
                      }}
                      onMouseEnter={e => e.currentTarget.style.opacity = 0.8}
                      onMouseLeave={e => e.currentTarget.style.opacity = 1}
                    >
                      Select All
                    </button>
                    <span style={{ color: 'var(--glass-border)' }}>|</span>
                    <button 
                      onClick={() => setSelectedUrls(new Set())}
                      style={{
                        background: 'transparent', border: 'none', color: 'hsl(var(--text-dim))', 
                        fontSize: '12px', fontWeight: 600, cursor: 'pointer', padding: 0,
                        transition: 'opacity 0.2s'
                      }}
                      onMouseEnter={e => e.currentTarget.style.opacity = 0.8}
                      onMouseLeave={e => e.currentTarget.style.opacity = 1}
                    >
                      Deselect All
                    </button>
                    <div style={{ fontSize: '13px', background: 'hsla(0,0%,100%,0.05)', padding: '6px 12px', borderRadius: '20px', border: '1px solid var(--glass-border)', marginLeft: '8px' }}>
                      <strong style={{ color: 'white' }}>{selectedUrls.size}</strong> / {discoveredUrls.length} selected
                    </div>
                  </div>
                </div>

                <div className="discovery-url-grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '12px' }}>
                  {discoveredUrls.map((item, idx) => {
                    const isSelected = selectedUrls.has(item.url);
                    const color = PAGE_TYPE_COLORS[item.page_type] || PAGE_TYPE_COLORS.other;
                    
                    return (
                      <div
                        key={idx}
                        onClick={() => toggleSelection(item.url)}
                        style={{
                          padding: '16px', borderRadius: '16px', cursor: 'pointer', transition: 'all 0.2s',
                          background: isSelected ? 'hsla(var(--primary), 0.08)' : 'hsla(0,0%,100%,0.02)',
                          border: `1px solid ${isSelected ? 'hsla(var(--primary), 0.4)' : 'var(--glass-border)'}`,
                          display: 'flex', gap: '16px', alignItems: 'flex-start'
                        }}
                        onMouseEnter={e => !isSelected && (e.currentTarget.style.background = 'hsla(0,0%,100%,0.05)')}
                        onMouseLeave={e => !isSelected && (e.currentTarget.style.background = 'hsla(0,0%,100%,0.02)')}
                      >
                        <div style={{
                          marginTop: '2px', width: '20px', height: '20px', borderRadius: '6px', flexShrink: 0,
                          display: 'flex', alignItems: 'center', justifyContent: 'center', transition: 'all 0.2s',
                          background: isSelected ? 'hsl(var(--primary))' : 'transparent',
                          border: isSelected ? 'none' : '1px solid var(--glass-border)',
                          color: isSelected ? 'white' : 'transparent'
                        }}>
                          <Check size={12} />
                        </div>
                        
                        <div style={{ flex: 1, minWidth: 0 }}>
                          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '6px', gap: '8px' }}>
                            <span style={{ fontWeight: 600, fontSize: '14px', color: 'white', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{item.label}</span>
                            <span style={{ 
                              padding: '2px 8px', borderRadius: '6px', fontSize: '10px', fontWeight: 700, letterSpacing: '0.05em', textTransform: 'uppercase', flexShrink: 0,
                              background: color.bg, color: color.text, border: `1px solid ${color.border}` 
                            }}>
                              {item.page_type}
                            </span>
                          </div>
                          
                          <a 
                             href={item.url ? (/^https?:\/\//i.test(item.url) ? item.url : `https://${item.url}`) : ''}
                             target="_blank"
                             rel="noopener noreferrer"
                             onClick={(e) => e.stopPropagation()}
                            style={{ 
                              display: 'flex', alignItems: 'center', gap: '6px', fontSize: '12px', 
                              color: 'hsl(var(--text-dim))', marginBottom: '12px', textDecoration: 'none',
                              width: 'fit-content', cursor: 'pointer', transition: 'color 0.2s'
                            }}
                            onMouseEnter={e => { e.currentTarget.style.color = 'hsl(var(--primary))'; e.currentTarget.style.textDecoration = 'underline'; }}
                            onMouseLeave={e => { e.currentTarget.style.color = 'hsl(var(--text-dim))'; e.currentTarget.style.textDecoration = 'none'; }}
                          >
                            <Link2 size={12} style={{ flexShrink: 0, opacity: 0.6 }} />
                            <span style={{ whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{item.url.replace(/^https?:\/\//, '')}</span>
                          </a>
                          
                          <div style={{ display: 'flex', alignItems: 'center', gap: '16px', fontSize: '11px', fontWeight: 500 }}>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '6px', color: 'hsl(var(--text-dim))' }}>
                              <div style={{ width: '4px', height: '4px', borderRadius: '50%', background: 'hsl(var(--text-dim))', opacity: 0.5 }} />
                              {item.source}
                            </div>
                            <div style={{ 
                              display: 'flex', alignItems: 'center', gap: '6px', 
                              color: item.confidence >= 0.7 ? 'hsl(var(--success))' : 'hsl(var(--warning))' 
                            }}>
                              <div style={{ width: '4px', height: '4px', borderRadius: '50%', background: item.confidence >= 0.7 ? 'hsl(var(--success))' : 'hsl(var(--warning))' }} />
                              {Math.round(item.confidence * 100)}% Match
                            </div>
                          </div>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </motion.div>
            )}

            {step === 'adding' && (
              <div style={{ textAlign: 'center', padding: '80px 20px' }}>
                <div style={{ marginBottom: '24px', display: 'flex', justifyContent: 'center' }}>
                   <motion.div animate={{ rotate: 360 }} transition={{ repeat: Infinity, duration: 2, ease: 'linear' }}>
                     <Loader2 size={48} style={{ color: 'hsl(var(--primary))' }} />
                   </motion.div>
                </div>
                <h3 style={{ fontSize: '20px', fontWeight: 600, color: 'white', marginBottom: '12px' }}>Initializing Monitoring</h3>
                <p style={{ color: 'hsl(var(--text-dim))', fontSize: '14px' }}>Registering {selectedUrls.size} endpoints into the analysis pipeline...</p>
              </div>
            )}
            
          </div>

          {/* Footer */}
          {step === 'selection' && (
            <div className="discovery-modal-footer" style={{ 
              padding: '20px 32px', 
              borderTop: '1px solid var(--glass-border)', 
              background: 'hsla(0,0%,100%,0.02)',
              display: 'flex', justifyContent: 'space-between', alignItems: 'center'
            }}>
              <p style={{ margin: 0, fontSize: '13px', color: 'hsl(var(--text-dim))' }}>URLs will be monitored on the 15th of every month.</p>
              <div style={{ display: 'flex', gap: '12px' }}>
                <button
                  onClick={onClose}
                  style={{
                    padding: '10px 20px', borderRadius: '10px',
                    background: 'hsla(0,0%,100%,0.05)', border: '1px solid var(--glass-border)',
                    color: 'white', cursor: 'pointer', fontFamily: 'inherit',
                    fontSize: '14px', fontWeight: 600, transition: 'all 0.2s',
                  }}
                  onMouseEnter={e => { e.currentTarget.style.background = 'hsla(0,0%,100%,0.1)' }}
                  onMouseLeave={e => { e.currentTarget.style.background = 'hsla(0,0%,100%,0.05)' }}
                >
                  Cancel
                </button>
                <button
                  onClick={handleBulkAdd}
                  disabled={selectedUrls.size === 0}
                  className="btn-primary"
                  style={{ padding: '10px 24px', display: 'flex', alignItems: 'center', gap: '8px', opacity: selectedUrls.size === 0 ? 0.5 : 1, cursor: selectedUrls.size === 0 ? 'not-allowed' : 'pointer' }}
                >
                  <Plus size={16} />
                  Add {selectedUrls.size} Targets
                </button>
              </div>
            </div>
          )}
        </motion.div>
      </div>
    </AnimatePresence>
  );
};

export default DiscoveryWizard;
