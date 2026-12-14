import React, { useEffect, useState } from 'react'
import ReactDOM from 'react-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { Megaphone, RefreshCw, Trash2, Check, AlertCircle, TrendingUp, ExternalLink, Filter, Zap, Clock, MessageSquareQuote, Eye, EyeOff } from 'lucide-react'
import { AdsService, CompetitorService } from '../services/api'
import { StatusModal } from '../components/common/StatusModal'

export const Ads = () => {
  const [ads, setAds] = useState([])
  const [competitors, setCompetitors] = useState([])
  const [loading, setLoading] = useState(true)
  const [loadingMore, setLoadingMore] = useState(false)
  const [platformFilter, setPlatformFilter] = useState('all')
  const [competitorFilter, setCompetitorFilter] = useState('all')
  const [relevantOnly, setRelevantOnly] = useState(true)
  const [isScraping, setIsScraping] = useState(false)
  const [isDeleting, setIsDeleting] = useState(false)
  const [toast, setToast] = useState(null)
  const [nextPage, setNextPage] = useState(null)
  const [totalCount, setTotalCount] = useState(0)
  const [statusModal, setStatusModal] = useState({ isOpen: false, type: 'success', title: '', message: '', onConfirm: null, loading: false })

  const showToast = (message, type = 'error') => {
    setToast({ message, type })
    setTimeout(() => setToast(null), 4000)
  }

  const fetchAds = async (isAppending = false, url = null) => {
    if (isAppending) setLoadingMore(true)
    else setLoading(true)

    try {
      const params = {}
      if (competitorFilter !== 'all') params.competitor_id = competitorFilter
      if (platformFilter !== 'all') params.platform = platformFilter
      if (!relevantOnly) params.relevant_only = 'false'

      // If we have a URL (from nextPage), we use it directly because it's already encoded with page params
      let data;
      if (url) {
        // Simple hack: axios needs just the relative path or full if absolute
        const response = await fetch(url, {
          credentials: 'include',
        });
        data = await response.json();
      } else {
        data = await AdsService.list(params);
      }

      if (!data) {
        throw new Error('No data received from server');
      }

      const newAds = data.results || data || [];
      setAds(prev => isAppending ? [...prev, ...newAds] : newAds);
      setNextPage(data.next || null);
      setTotalCount(data.count || newAds.length);
    } catch (err) {
      console.error('Failed to load ads', err)
      showToast('Error loading creative assets.')
    } finally {
      setLoading(false)
      setLoadingMore(false)
    }
  }

  // Load competitors once
  useEffect(() => {
    CompetitorService.list().then(data => {
      setCompetitors(data.results || data)
    })
  }, [])

  // Re-fetch ads when filters change
  useEffect(() => {
    fetchAds(false);
  }, [competitorFilter, platformFilter, relevantOnly])

  const handleLoadMore = () => {
    if (nextPage) {
      fetchAds(true, nextPage);
    }
  }

  // Since filtering is on server, filteredAds is just ads
  const groupedAds = ads.reduce((acc, ad) => {
    const theme = ad.variant_group_theme || 'Ungrouped Creatives';
    if (!acc[theme]) acc[theme] = [];
    acc[theme].push(ad);
    return acc;
  }, {});

  const getPlatformIcon = (platform) => {
    return platform === 'meta' ? 'Meta' : 'Google'
  }

  const handleTriggerScrape = async () => {
    if (competitorFilter === 'all') return;
    setIsScraping(true);
    try {
      await CompetitorService.triggerAdScrape(competitorFilter);
      showToast('Ad scraping task triggered! Assets will populate shortly.', 'success');
    } catch (err) {
      showToast(`Failed to trigger scrape: ${err.message}`);
    } finally {
      setIsScraping(false);
    }
  }

  const handleDeleteAll = () => {
    if (competitorFilter === 'all') return;
    setStatusModal({
      isOpen: true,
      type: 'confirm',
      title: 'Clear Creative Library?',
      message: `Are you sure you want to flush all creative assets for ${competitorName}? The library will remain empty until the next ad intelligence sync.`,
      confirmLabel: 'Flush Library',
      loading: false,
      onConfirm: onConfirmDelete,
      onCancel: () => setStatusModal({ isOpen: false })
    });
  }

  const onConfirmDelete = async () => {
    setStatusModal(prev => ({ ...prev, loading: true }));
    setIsDeleting(true);
    try {
      const resp = await AdsService.deleteAll(competitorFilter);
      showToast(resp.message || 'Ads deleted successfully', 'success');
      setAds([]);
      setTotalCount(0);
      setNextPage(null);
      setStatusModal({ isOpen: false });
    } catch (err) {
      showToast(`Failed to delete ads: ${err.message}`);
      setStatusModal({ isOpen: false });
    } finally {
      setIsDeleting(false);
    }
  }

  const competitorName = competitors.find(c => c.id?.toString() === competitorFilter)?.name || 'this competitor'

  // Ensure landing URLs are always absolute — fallback to Meta Ad Library link
  const getAdUrl = (ad) => {
    const url = ad.landing_url || ''
    if (!url) return ad.external_ad_id ? `https://www.facebook.com/ads/library/?id=${ad.external_ad_id}` : null
    if (url.startsWith('http')) return url
    if (url.startsWith('/')) return `https://www.facebook.com${url}`
    return ad.external_ad_id ? `https://www.facebook.com/ads/library/?id=${ad.external_ad_id}` : null
  }

  // Detect stale/noisy body text from old DB records (e.g. "3 ads use this creative and text")
  const isNoiseText = (text) => {
    if (!text || !text.trim()) return true
    return /^\d+\s+ads?\s+use\s+this/i.test(text.trim())
  }


  return (
    <>
      {/* Cloned Delete Confirmation Modal (Manual implementation from Competitors.jsx) */}
      <StatusModal 
        isOpen={statusModal.isOpen}
        type={statusModal.type}
        title={statusModal.title}
        message={statusModal.message}
        confirmLabel={statusModal.confirmLabel}
        loading={statusModal.loading}
        onConfirm={statusModal.onConfirm}
        onCancel={statusModal.onCancel}
      />

      <div className="animate-fade-in">

      <header style={{ marginBottom: '28px' }}>
        {/* Title + Actions row */}
        <div className="ads-header-row" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '20px' }}>
          <div>
            <h1 style={{ fontSize: '32px', display: 'flex', alignItems: 'center', gap: '14px' }}>
              Ad <span className="text-gradient">Intelligence</span>
              <span style={{ fontSize: '10px', fontWeight: 700, padding: '4px 12px', borderRadius: '20px', background: 'hsla(220, 90%, 60%, 0.12)', color: 'hsl(220, 90%, 70%)', border: '1px solid hsla(220, 90%, 60%, 0.25)', textTransform: 'uppercase', letterSpacing: '0.06em' }}>Meta</span>
            </h1>
            <p style={{ color: 'hsl(var(--text-dim))', marginTop: '8px', fontSize: '15px' }}>
              {totalCount > 0
                ? `${ads.length} of ${totalCount} creatives across ${Object.keys(groupedAds).length} messaging themes`
                : 'Track competitor ad creatives and messaging strategies'}
            </p>
          </div>

          <div className="ads-header-actions" style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
            <button
              className="btn-primary"
              onClick={handleTriggerScrape}
              disabled={isScraping || isDeleting || competitorFilter === 'all'}
              title={competitorFilter === 'all' ? 'Select a competitor to sync' : 'Pull latest ads from Meta'}
              style={{
                display: 'flex', alignItems: 'center', gap: '8px',
                padding: '10px 20px', fontSize: '14px', fontWeight: 600,
                opacity: competitorFilter === 'all' ? 0.4 : 1,
              }}
            >
              <RefreshCw size={15} className={isScraping ? 'animate-spin' : ''} />
              {isScraping ? 'Syncing...' : 'Sync Ads'}
            </button>

            <button
              className="btn-secondary"
              onClick={() => fetchAds(false)}
              disabled={loading || isScraping}
              style={{ display: 'flex', alignItems: 'center', gap: '6px', padding: '10px 16px', fontSize: '14px' }}
            >
              <Zap size={14} />
              Refresh
            </button>

            {competitorFilter !== 'all' && (
              <button
                onClick={handleDeleteAll}
                disabled={isDeleting || isScraping}
                style={{
                  display: 'flex', alignItems: 'center', gap: '6px',
                  padding: '10px 14px', fontSize: '13px', fontWeight: 500,
                  background: 'hsla(var(--danger), 0.08)',
                  border: '1px solid hsla(var(--danger), 0.25)',
                  color: 'hsl(var(--danger))',
                  borderRadius: '10px', cursor: 'pointer',
                  transition: 'all 0.2s',
                }}
              >
                <Trash2 size={14} className={isDeleting ? 'animate-pulse' : ''} />
                {isDeleting ? 'Clearing...' : 'Clear'}
              </button>
            )}
          </div>
        </div>

        {/* Filters row */}
          <div className="ads-filters-row" style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
            <select
              className="glass-select"
              value={competitorFilter}
              onChange={(e) => setCompetitorFilter(e.target.value)}
              style={{ width: '160px', fontWeight: 500 }}
            >
              <option value="all">All Competitors</option>
              {competitors.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}
            </select>

            <select
              className="glass-select"
              value={platformFilter}
              onChange={(e) => setPlatformFilter(e.target.value)}
              style={{ fontWeight: 500 }}
            >
              <option value="all">All Platforms</option>
              <option value="meta">Meta / Facebook</option>
            </select>

          {competitorFilter === 'all' && (
            <span style={{ fontSize: '12px', color: 'hsl(var(--text-dim))', display: 'flex', alignItems: 'center', gap: '4px' }}>
              <Clock size={12} /> Select a competitor to enable Sync
            </span>
          )}

          {/* Relevance toggle */}
          <button
            onClick={() => setRelevantOnly(v => !v)}
            className="btn-secondary"
            style={{
              display: 'flex', alignItems: 'center', gap: '6px',
              padding: '8px 14px', fontSize: '12px', fontWeight: 600,
              background: relevantOnly ? 'hsla(160, 60%, 45%, 0.1)' : 'hsla(var(--danger), 0.08)',
              border: `1px solid ${relevantOnly ? 'hsla(160, 60%, 45%, 0.25)' : 'hsla(var(--danger), 0.25)'}`,
              color: relevantOnly ? 'hsl(160, 60%, 50%)' : 'hsl(var(--danger))',
              marginLeft: 'auto',
            }}
            title={relevantOnly ? 'Hiding irrelevant ads' : 'Showing all ads'}
          >
            {relevantOnly ? <Eye size={14} /> : <EyeOff size={14} />}
            {relevantOnly ? 'Relevant Only' : 'All Ads'}
          </button>
        </div>
      </header>

      {loading ? (
        <div style={{ textAlign: 'center', padding: '100px', color: 'hsl(var(--text-dim))' }}>
          <motion.div animate={{ rotate: 360 }} transition={{ repeat: Infinity, duration: 3 }}>
            <Megaphone size={48} />
          </motion.div>
          <p style={{ marginTop: '16px' }}>Scaning creative library...</p>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '40px' }}>
          {Object.entries(groupedAds).map(([theme, themeAds]) => (
            <div key={theme} className="ad-group-section">
              <h3 style={{ marginBottom: '20px', fontSize: '18px', color: 'white', display: 'flex', alignItems: 'center', gap: '10px', borderBottom: '1px solid var(--glass-border)', paddingBottom: '12px', fontWeight: 600 }}>
                <Filter size={18} style={{ opacity: 0.5 }} />
                {theme}
                <span style={{ fontSize: '11px', fontWeight: 700, background: 'hsla(var(--primary), 0.1)', padding: '2px 10px', borderRadius: '12px', color: 'hsl(var(--primary))' }}>
                  {themeAds.length}
                </span>
              </h3>
              
              <div className="ads-grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(340px, 1fr))', gap: '24px' }}>
                <AnimatePresence>
                  {themeAds.map((ad, i) => (
                    <motion.div 
                      key={ad.id}
                      className="glass-card"
                      initial={{ opacity: 0, y: 20 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: i * 0.05 }}
                      style={{ padding: '0', overflow: 'hidden', display: 'flex', flexDirection: 'column' }}
                    >
                      {/* Visual Header Block (Display actual media if available) */}
                      <div style={{
                        height: '200px',
                        background: '#0f0f15',
                        position: 'relative',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        borderBottom: '1px solid var(--glass-border)',
                        overflow: 'hidden'
                      }}>
                        {ad.media_url ? (
                          <div style={{ width: '100%', height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', background: '#0f0f15' }}>
                            <img 
                              src={ad.media_url} 
                              alt="Ad Creative" 
                              style={{ 
                                maxWidth: '100%',
                                maxHeight: '100%',
                                objectFit: 'contain',
                                transition: 'transform 0.5s ease'
                              }}
                              className="ad-image-hover"
                              onError={(e) => { e.target.style.display = 'none'; }}
                            />
                          </div>
                        ) : (
                          <MessageSquareQuote size={48} strokeWidth={1} color={ad.platform === 'meta' ? 'hsla(220, 90%, 60%, 0.4)' : 'hsla(30, 90%, 55%, 0.4)'} />
                        )}

                        {/* Translucent overlay for better badge readability */}
                        {ad.media_url && (
                          <div style={{ 
                            position: 'absolute', 
                            inset: 0, 
                            background: 'linear-gradient(to bottom, rgba(0,0,0,0.3) 0%, transparent 40%, transparent 60%, rgba(0,0,0,0.6) 100%)' 
                          }} />
                        )}

                        {/* Top Badges */}
                        <div style={{ position: 'absolute', top: '16px', left: '16px', display: 'flex', gap: '8px' }}>
                          <span style={{
                            padding: '4px 10px', fontSize: '10px', fontWeight: 800,
                            textTransform: 'uppercase', borderRadius: '20px',
                            background: 'rgba(0,0,0,0.5)', backdropFilter: 'blur(4px)',
                            color: '#fff', letterSpacing: '0.08em', border: '1px solid rgba(255,255,255,0.1)'
                          }}>
                            {ad.platform === 'meta' ? 'Meta' : 'Google'}
                          </span>
                          {ad.cta_text && (
                            <span 
                              title={`CTA: ${ad.cta_text}`}
                              style={{
                                padding: '4px 10px', fontSize: '9px', fontWeight: 600,
                                borderRadius: '20px', background: 'rgba(255,255,255,0.1)',
                                backdropFilter: 'blur(4px)', color: '#fff', border: '1px solid rgba(255,255,255,0.1)',
                                maxWidth: '140px',
                                overflow: 'hidden',
                                textOverflow: 'ellipsis',
                                whiteSpace: 'nowrap',
                                display: 'inline-block',
                                verticalAlign: 'middle'
                              }}
                            >
                              CTA: {ad.cta_text}
                            </span>
                          )}
                        </div>

                        {/* Performance chip */}
                        <div style={{ position: 'absolute', top: '16px', right: '16px' }}>
                           <div className="glass-card" style={{ padding: '4px 10px', borderRadius: '20px', background: 'hsla(var(--primary), 0.8)', border: 'none', display: 'flex', alignItems: 'center', gap: '4px' }}>
                              <TrendingUp size={12} color="#fff" />
                              <span style={{ fontSize: '11px', fontWeight: 700, color: '#fff' }}>{ad.performance_score || 0}</span>
                           </div>
                        </div>
                      </div>

                      {/* Ad Content */}
                      <div style={{ padding: '16px 20px 20px', flex: 1, display: 'flex', flexDirection: 'column' }}>

                        {/* Headline */}
                        {!isNoiseText(ad.headline) && (
                          <p style={{ fontSize: '15px', fontWeight: 600, lineHeight: '1.5', marginBottom: '10px', color: 'white' }}>
                            {ad.headline}
                          </p>
                        )}

                        {/* Ad body copy */}
                        <p 
                          title={!isNoiseText(ad.body_text) ? ad.body_text : undefined}
                          style={{
                            fontSize: '14px', lineHeight: '1.7', marginBottom: '14px', fontWeight: 400,
                            display: '-webkit-box', WebkitLineClamp: 4,
                            WebkitBoxOrient: 'vertical', overflow: 'hidden',
                            color: isNoiseText(ad.body_text) ? 'hsl(var(--text-dim))' : 'hsl(var(--text))',
                            fontStyle: isNoiseText(ad.body_text) ? 'italic' : 'normal',
                          }}
                        >
                          {!isNoiseText(ad.body_text) ? ad.body_text : ''}
                        </p>

                        {/* Meta row: competitor + CTA */}
                        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '12px', flexWrap: 'wrap' }}>
                          {ad.competitor_name && (
                            <span style={{ fontSize: '11px', fontWeight: 600, padding: '3px 10px', borderRadius: '6px', background: 'hsla(var(--bg-card), 0.5)', color: 'hsl(var(--text-dim))', border: '1px solid var(--glass-border)' }}>
                              {ad.competitor_name}
                            </span>
                          )}
                          {ad.cta_text && (
                            <span style={{ fontSize: '11px', fontWeight: 600, padding: '3px 10px', borderRadius: '6px', background: 'hsla(var(--primary), 0.1)', color: 'hsl(var(--primary))', border: '1px solid hsla(var(--primary), 0.2)' }}>
                              → {ad.cta_text}
                            </span>
                          )}
                        </div>

                        {/* Footer: first seen date + view link */}
                        <div style={{ marginTop: 'auto', paddingTop: '14px', borderTop: '1px solid var(--glass-border)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                           <div>
                              <p style={{ fontSize: '11px', color: 'hsl(var(--text-dim))' }}>
                                <span style={{ opacity: 0.4 }}>First seen </span>
                                {new Date(ad.first_seen).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })}
                              </p>
                           </div>
                           {(() => {
                             const url = getAdUrl(ad)
                             return url ? (
                               <a
                                 href={url}
                                 target="_blank"
                                 rel="noopener noreferrer"
                                 style={{
                                   display: 'flex', alignItems: 'center', gap: '6px',
                                   padding: '7px 14px', fontSize: '12px', fontWeight: 600,
                                   background: 'hsla(var(--primary), 0.1)',
                                   color: 'hsl(var(--primary))',
                                   border: '1px solid hsla(var(--primary), 0.2)',
                                   borderRadius: '8px', textDecoration: 'none',
                                 }}
                               >
                                 View Ad <ExternalLink size={12} />
                               </a>
                             ) : (
                               <span style={{ fontSize: '11px', opacity: 0.3 }}>No link</span>
                             )
                           })()}
                        </div>
                      </div>
                    </motion.div>
                  ))}
                </AnimatePresence>
              </div>
            </div>
          ))}

          {ads.length === 0 && (
            <div className="glass-card ads-empty" style={{ gridColumn: '1 / -1', textAlign: 'center', padding: '100px', color: 'hsl(var(--text-dim))' }}>
              No creative assets found matching your criteria.
            </div>
          )}

          {nextPage && (
            <div className="ads-load-more" style={{ textAlign: 'center', marginTop: '32px', paddingBottom: '40px' }}>
              <button 
                className="btn-primary" 
                onClick={handleLoadMore} 
                disabled={loadingMore}
                style={{ padding: '12px 28px', minWidth: '200px', fontSize: '14px', fontWeight: 600 }}
              >
                {loadingMore ? (
                  <><RefreshCw size={16} className="animate-spin" /> Loading...</>
                ) : (
                  <>Load More <span style={{ opacity: 0.5, fontWeight: 400 }}>({totalCount - ads.length} remaining)</span></>
                )}
              </button>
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

