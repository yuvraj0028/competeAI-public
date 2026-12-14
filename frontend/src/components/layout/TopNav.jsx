import React, { useState, useEffect, useRef, useMemo } from 'react'
import { Bell, Search, Activity, AlertCircle, Target, Menu, Shield, Radio, MessageSquare, TrendingUp, Lightbulb, Eye, FileText, GitCompare, Link as LinkIcon } from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'
import { SignalsService, SearchService } from '../../services/api'
import { Link, useNavigate } from 'react-router-dom'

const ENTITY_CONFIG = [
  {
    key: 'competitors',
    label: 'Competitors',
    icon: Target,
    color: 'var(--primary)',
    nav: (item) => `/competitors/${item.id}`,
    renderSub: (item) => item.domain,
  },
  {
    key: 'signals',
    label: 'Signals',
    icon: Activity,
    color: 'var(--secondary)',
    nav: (item) => `/signals?search=${encodeURIComponent(item.title)}`,
    renderSub: (item) => `${item.competitor_name} \u2022 ${item.impact}`,
  },
  {
    key: 'change_events',
    label: 'Changes',
    icon: GitCompare,
    color: '#f59e0b',
    nav: () => '/signals',
    renderSub: (item) => `${item.competitor_name} \u2022 severity ${item.severity}/10`,
  },
  {
    key: 'battlecards',
    label: 'Battlecards',
    icon: Shield,
    color: '#10b981',
    nav: () => '/battlecards',
    renderSub: (item) => `${item.competitor_name} \u2022 v${item.version}`,
  },
  {
    key: 'ads',
    label: 'Ads',
    icon: Radio,
    color: '#f59e0b',
    nav: () => '/ads',
    renderSub: (item) => `${item.competitor_name} \u2022 ${item.platform}`,
  },
  {
    key: 'win_loss',
    label: 'Win/Loss',
    icon: TrendingUp,
    color: '#22c55e',
    nav: () => '/win-loss',
    renderSub: (item) => `${item.outcome} \u2022 ${item.competitor_name || 'Unknown'}`,
  },
  {
    key: 'win_loss_insights',
    label: 'Win/Loss Insights',
    icon: Lightbulb,
    color: '#eab308',
    nav: () => '/win-loss',
    renderSub: (item) => `${item.insight_type} \u2022 ${item.competitor_name}`,
  },
  {
    key: 'predictions',
    label: 'Predictions',
    icon: Eye,
    color: '#8b5cf6',
    nav: () => '/predictions',
    renderSub: (item) => `${item.competitor_name} \u2022 ${(item.confidence * 100).toFixed(0)}% confidence`,
  },
  {
    key: 'rfp_analyses',
    label: 'RFP Analyses',
    icon: FileText,
    color: '#64748b',
    nav: () => '/rfp-assistant',
    renderSub: (item) => `${item.competitors_detected?.length || 0} competitors detected`,
  },
  {
    key: 'chat_sessions',
    label: 'Chat Sessions',
    icon: MessageSquare,
    color: '#3b82f6',
    nav: () => '/chat',
    renderSub: (item) => item.title || 'Untitled session',
  },
  {
    key: 'monitored_urls',
    label: 'Monitored URLs',
    icon: LinkIcon,
    color: '#06b6d4',
    nav: (item) => `/competitors/${item.competitor_id}`,
    renderSub: (item) => `${item.competitor_name} \u2022 ${item.page_type}`,
  },
  {
    key: 'notifications',
    label: 'Notifications',
    icon: Bell,
    color: '#f43f5e',
    nav: () => '/signals',
    renderSub: (item) => item.message || item.notification_type,
  },
]

export const TopNav = ({ onToggleSidebar }) => {
  const navigate = useNavigate()
  const [showNotifications, setShowNotifications] = useState(false)
  const [notifications, setNotifications] = useState([])
  const [searchQuery, setSearchQuery] = useState('')
  const [searchResults, setSearchResults] = useState({})
  const [isSearching, setIsSearching] = useState(false)
  const [showSearchDropdown, setShowSearchDropdown] = useState(false)
  const dropdownRef = useRef(null)
  const searchRef = useRef(null)

  useEffect(() => {
    SignalsService.list().then(data => {
      const results = data.results || data;
      setNotifications(results.slice(0, 3));
    }).catch(err => console.error(err));

    const handleClickOutside = (event) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
        setShowNotifications(false);
      }
      if (searchRef.current && !searchRef.current.contains(event.target)) {
        setShowSearchDropdown(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  useEffect(() => {
    const delayDebounceFn = setTimeout(() => {
      if (searchQuery.trim().length >= 3) {
        setIsSearching(true);
        SearchService.query(searchQuery)
          .then(data => {
            setSearchResults(data);
            setShowSearchDropdown(true);
          })
          .catch(err => console.error(err))
          .finally(() => setIsSearching(false));
      } else {
        setSearchResults({});
        setShowSearchDropdown(false);
      }
    }, 300);
    return () => clearTimeout(delayDebounceFn);
  }, [searchQuery]);

  const hasAnyResults = useMemo(() => {
    return ENTITY_CONFIG.some(cfg => {
      const items = searchResults[cfg.key];
      return Array.isArray(items) && items.length > 0;
    });
  }, [searchResults]);

  const handleItemClick = (cfg, item) => {
    setShowSearchDropdown(false);
    setSearchQuery('');
    navigate(cfg.nav(item));
  };

  return (
    <header className="top-nav">
      <button className="topnav-mobile-toggle" onClick={onToggleSidebar} aria-label="Toggle sidebar">
        <Menu size={20} />
      </button>
      <div className="search-bar" style={{ flex: 1, maxWidth: '440px' }} ref={searchRef}>
        <div style={{ position: 'relative' }}>
          <div style={{ position: 'absolute', left: '16px', top: '50%', transform: 'translateY(-50%)', opacity: 0.4, zIndex: 10 }}>
            <Search size={16} />
          </div>
          <input 
            type="text" 
            placeholder="Search everything..." 
            className="glass-card"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            onFocus={() => { if (searchQuery.trim().length >= 3) setShowSearchDropdown(true) }}
            style={{ 
              width: '100%', 
              padding: '12px 64px 12px 44px', 
              fontSize: '14px',
              borderRadius: '12px',
              height: '44px',
              color: 'white',
              background: 'rgba(255, 255, 255, 0.02)',
              border: searchQuery ? '1px solid hsla(var(--primary), 0.5)' : '1px solid hsla(0, 0%, 100%, 0.08)',
              transition: 'all 0.2s cubic-bezier(0.4, 0, 0.2, 1)',
              outline: 'none',
              boxShadow: searchQuery ? '0 10px 30px -10px rgba(0,0,0,0.5)' : 'none'
            }} 
          />
          <div className="search-kbd-hint" style={{ position: 'absolute', right: '16px', top: '50%', transform: 'translateY(-50%)', display: 'flex', gap: '4px', alignItems: 'center', pointerEvents: 'none', opacity: isSearching ? 0 : 0.4 }}>
            <kbd style={{ background: 'rgba(255,255,255,0.1)', padding: '2px 5px', borderRadius: '4px', fontSize: '10px', fontFamily: 'sans-serif' }}>⌘</kbd>
            <kbd style={{ background: 'rgba(255,255,255,0.1)', padding: '2px 5px', borderRadius: '4px', fontSize: '10px', fontFamily: 'sans-serif' }}>K</kbd>
          </div>
          
          <AnimatePresence>
            {showSearchDropdown && (hasAnyResults || isSearching) && (
              <motion.div
                initial={{ opacity: 0, y: 4, scale: 0.99 }}
                animate={{ opacity: 1, y: 0, scale: 1 }}
                exit={{ opacity: 0, y: 2, scale: 0.99 }}
                transition={{ duration: 0.15 }}
                style={{
                  position: 'absolute',
                  top: 'calc(100% + 8px)',
                  left: 0,
                  right: 0,
                  zIndex: 100,
                  background: '#0D0D0D',
                  backdropFilter: 'blur(40px)',
                  borderRadius: '12px',
                  border: '1px solid hsla(0, 0%, 100%, 0.1)',
                  boxShadow: '0 30px 60px -12px rgba(0,0,0,0.9)',
                  overflow: 'hidden'
                }}
              >
                <div style={{ height: '1.5px', width: '100%', background: 'transparent', position: 'relative', overflow: 'hidden' }}>
                  {isSearching && (
                    <motion.div 
                      animate={{ x: ['-100%', '200%'] }}
                      transition={{ duration: 0.8, repeat: Infinity, ease: 'linear' }}
                      style={{ 
                        position: 'absolute',
                        height: '100%', 
                        width: '50%', 
                        background: 'linear-gradient(90deg, transparent, hsl(var(--primary)), transparent)' 
                      }}
                    />
                  )}
                </div>

                <div style={{ padding: '8px', maxHeight: '420px', overflowY: 'auto' }}>
                  {ENTITY_CONFIG.map(cfg => {
                    const items = searchResults[cfg.key];
                    if (!Array.isArray(items) || items.length === 0) return null;
                    const Icon = cfg.icon;
                    return (
                      <div key={cfg.key} style={{ marginBottom: '8px' }}>
                        <div style={{ fontSize: '11px', fontWeight: 700, color: 'rgba(255,255,255,0.3)', padding: '12px 12px 8px', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                          {cfg.label}
                        </div>
                        {items.map((item, idx) => (
                          <div 
                            key={`${cfg.key}-${item.id || idx}`}
                            onClick={() => handleItemClick(cfg, item)}
                            className="search-item-hover"
                            style={{ 
                              padding: '12px', 
                              display: 'flex', 
                              alignItems: 'center', 
                              gap: '16px', 
                              borderRadius: '10px', 
                              cursor: 'pointer',
                              transition: 'all 0.2s cubic-bezier(0.16, 1, 0.3, 1)'
                            }}
                          >
                            <div style={{ 
                              width: '40px', height: '40px', borderRadius: '10px', 
                              background: `linear-gradient(135deg, hsla(var(--primary), 0.2), hsla(var(--primary), 0.05))`, 
                              display: 'flex', alignItems: 'center', justifyContent: 'center', 
                              color: cfg.color,
                              border: `1px solid ${cfg.color}1A`,
                            }}>
                              <Icon size={20} />
                            </div>
                            <div style={{ flex: 1, minWidth: 0 }}>
                              <div style={{ fontSize: '14px', fontWeight: 600, color: 'rgba(255,255,255,0.9)', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                                {item.title || item.name || item.headline || item.deal_name || item.predicted_action || item.label || item.ai_summary || item.content || item.url || item.competitor_name || 'Untitled'}
                              </div>
                              <div style={{ fontSize: '12px', color: 'rgba(255,255,255,0.4)', marginTop: '2px', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                                {cfg.renderSub(item)}
                              </div>
                            </div>
                          </div>
                        ))}
                      </div>
                    );
                  })}
                  
                  {!isSearching && !hasAnyResults && searchQuery && (
                    <div style={{ padding: '48px 24px', textAlign: 'center' }}>
                      <div style={{ opacity: 0.3, marginBottom: '12px' }}>
                        <Search size={32} strokeWidth={1.5} />
                      </div>
                      <div style={{ fontSize: '15px', fontWeight: 600, color: 'rgba(255,255,255,0.5)' }}>No results for "{searchQuery}"</div>
                      <div style={{ fontSize: '13px', color: 'rgba(255,255,255,0.3)', marginTop: '4px' }}>Refine your search term and try again</div>
                    </div>
                  )}
                </div>
                
                <div style={{ padding: '12px 20px', borderTop: '1px solid hsla(0, 0%, 100%, 0.05)', display: 'flex', justifyContent: 'space-between', alignItems: 'center', background: 'rgba(255,255,255,0.01)' }}>
                   <div style={{ display: 'flex', gap: '16px' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '11px', color: 'rgba(255,255,255,0.3)' }}>
                        <span style={{ padding: '2px 4px', background: 'hsla(0, 0%, 100%, 0.05)', borderRadius: '3px', border: '1px solid hsla(0, 0%, 100%, 0.05)' }}>↑↓</span> Navigate
                      </div>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '11px', color: 'rgba(255,255,255,0.3)' }}>
                        <span style={{ padding: '2px 4px', background: 'hsla(0, 0%, 100%, 0.05)', borderRadius: '3px', border: '1px solid hsla(0, 0%, 100%, 0.05)' }}>↵</span> Select
                      </div>
                   </div>
                   <div style={{ fontSize: '11px', color: 'hsla(var(--primary), 0.5)', fontWeight: 600 }}>
                     Global Intelligence Search
                   </div>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </div>

      <div className="nav-actions" style={{ display: 'flex', alignItems: 'center', gap: '20px' }}>
        <div style={{ position: 'relative' }} ref={dropdownRef}>
          <button 
            onClick={() => setShowNotifications(!showNotifications)}
            style={{ 
              background: 'none', 
              border: 'none', 
              color: 'white', 
              cursor: 'pointer', 
              opacity: showNotifications ? 1 : 0.8,
              transition: 'all 0.2s',
              position: 'relative'
            }}
          >
            <Bell size={20} />
            {notifications.length > 0 && (
              <span style={{ position: 'absolute', top: '-4px', right: '-4px', width: '8px', height: '8px', borderRadius: '50%', background: 'hsl(var(--danger))' }} />
            )}
          </button>

          <AnimatePresence>
            {showNotifications && (
               <motion.div
                initial={{ opacity: 0, y: 10, scale: 0.95 }}
                animate={{ opacity: 1, y: 0, scale: 1 }}
                exit={{ opacity: 0, y: 10, scale: 0.95 }}
                transition={{ duration: 0.15 }}
                className="notification-dropdown"
                style={{
                  position: 'absolute',
                  top: '48px',
                  right: 0,
                  width: '340px',
                  zIndex: 100,
                  display: 'flex',
                  flexDirection: 'column'
                }}
              >
                <div style={{ padding: '20px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid hsla(0,0%,100%,0.05)' }}>
                  <h3 style={{ fontSize: '15px', fontWeight: 700, margin: 0 }}>Intelligence Feed</h3>
                  <Link to="/signals" onClick={() => setShowNotifications(false)} style={{ fontSize: '12px', color: 'hsl(var(--primary))', fontWeight: 600, textDecoration: 'none' }}>View All</Link>
                </div>

                <div style={{ maxHeight: '400px', overflowY: 'auto' }}>
                  {notifications.length === 0 ? (
                    <p style={{ fontSize: '13px', color: 'hsl(var(--text-dim))', textAlign: 'center', padding: '40px 20px' }}>No new signals detected.</p>
                  ) : (
                    notifications.map(sig => (
                      <Link 
                        to="/signals" 
                        key={sig.id} 
                        className="notification-item"
                        onClick={() => setShowNotifications(false)}
                      >
                        <div style={{ 
                          width: '36px', height: '36px', borderRadius: '10px', 
                          background: sig.impact_score > 70 ? 'hsla(var(--danger), 0.1)' : 'hsla(var(--primary), 0.1)',
                          color: sig.impact_score > 70 ? 'hsl(var(--danger))' : 'hsl(var(--primary))',
                          display: 'flex', alignItems: 'center', justifyContent: 'center',
                          flexShrink: 0
                        }}>
                          {sig.impact_score > 70 ? <AlertCircle size={18} /> : <Activity size={18} />}
                        </div>
                        <div style={{ flex: 1 }}>
                          <div style={{ fontSize: '13px', fontWeight: 600, marginBottom: '2px', color: 'white' }}>{sig.title}</div>
                          <div style={{ fontSize: '11px', color: 'hsl(var(--text-dim))', display: '-webkit-box', WebkitLineClamp: 2, WebkitBoxOrient: 'vertical', overflow: 'hidden', lineHeight: '1.4' }}>
                            {sig.summary}
                          </div>
                        </div>
                      </Link>
                    ))
                  )}
                </div>
                
                <div style={{ padding: '12px', textAlign: 'center', background: 'hsla(0,0%,100%,0.02)', borderTop: '1px solid hsla(0,0%,100%,0.05)' }}>
                   <span style={{ fontSize: '11px', color: 'hsl(var(--text-dim))', textTransform: 'uppercase', letterSpacing: '0.05em', fontWeight: 700 }}>Real-time Monitoring Active</span>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </div>
    </header>
  )
}
