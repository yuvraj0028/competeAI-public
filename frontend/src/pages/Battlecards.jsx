import React, { useEffect, useState, useMemo } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { 
  Sword, Shield, Target, TrendingUp, Zap, AlertTriangle, 
  ChevronRight, MessageSquare, DollarSign, List, BarChart3, 
  ArrowRightLeft, ExternalLink, RefreshCw, Clock, Brain, Lightbulb, BookOpen
} from 'lucide-react'
import { BattlecardService, WinLossService } from '../services/api'
import { Button } from '../components/common/Button'

export const Battlecards = () => {
  const [battlecards, setBattlecards] = useState([])
  const [selectedId, setSelectedId] = useState(null)
  const [selectedCard, setSelectedCard] = useState(null)
  const [loading, setLoading] = useState(true)
  const [activeTab, setActiveTab] = useState('overview')
  const [winLossInsights, setWinLossInsights] = useState([])
  const [insightsLoading, setInsightsLoading] = useState(false)

  useEffect(() => {
    fetchList()
  }, [])

  const fetchList = async () => {
    setLoading(true)
    try {
      const data = await BattlecardService.list()
      const cards = data.results || data
      setBattlecards(cards)
      if (cards.length > 0 && !selectedId) {
        setSelectedId(cards[0].id)
      }
    } catch (err) {
      console.error('Failed to load battlecards', err)
    } finally {
      if (!selectedId) setLoading(false)
    }
  }

  useEffect(() => {
    if (selectedId) {
      fetchDetail(selectedId)
    }
  }, [selectedId])

  const competitorId = selectedCard?.competitor
  useEffect(() => {
    if (!competitorId) { setWinLossInsights([]); return }
    setInsightsLoading(true)
    WinLossService.insights({ competitor_id: competitorId })
      .then(res => setWinLossInsights(res?.results || res || []))
      .catch(() => setWinLossInsights([]))
      .finally(() => setInsightsLoading(false))
  }, [competitorId])

  const fetchDetail = async (id) => {
    setLoading(true)
    try {
      const fullCard = await BattlecardService.get(id)
      setSelectedCard(fullCard)
    } catch (err) {
      console.error('Failed to load card details', err)
    } finally {
      setLoading(false)
    }
  }

  const [exporting, setExporting] = useState(false);

  const handleExportPDF = async (id, name) => {
    if (exporting) return;
    setExporting(true);
    try {
      const blob = await BattlecardService.exportPdf(id);
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `CompeteAI_Battlecard_${name.replace(/\s+/g, '_')}.pdf`);
      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch (err) {
      console.error('Failed to export PDF', err);
    } finally {
      setExporting(false);
    }
  };

  const content = selectedCard?.content || {}

  const TabButton = ({ id, label, icon: Icon }) => (
    <button 
      onClick={() => setActiveTab(id)}
      style={{
        padding: '12px 20px',
        background: activeTab === id ? 'hsla(var(--primary), 0.1)' : 'transparent',
        border: 'none',
        borderBottom: activeTab === id ? '2px solid hsl(var(--primary))' : '2px solid transparent',
        color: activeTab === id ? 'white' : 'hsl(var(--text-dim))',
        cursor: 'pointer',
        display: 'flex',
        alignItems: 'center',
        gap: '10px',
        fontWeight: 600,
        fontSize: '14px',
        transition: 'all 0.2s'
      }}
    >
      <Icon size={16} />
      {label}
    </button>
  )

  return (
    <div className="page-battlecards animate-fade-in" style={{ height: 'calc(100vh - 120px)', display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
      <header className="battlecards-page-header" style={{ marginBottom: '24px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexShrink: 0 }}>
        <div>
          <h1 style={{ fontSize: '32px' }}>Sales <span className="text-gradient">Battlecards</span></h1>
          <p style={{ color: 'hsl(var(--text-dim))', marginTop: '4px' }}>Strategic tactical guides built from real-time competitive intel.</p>
        </div>
        <button className="btn-primary" style={{ background: 'hsla(var(--bg-card), 0.5)', border: '1px solid var(--glass-border)' }} onClick={fetchList} disabled={loading}>
          <RefreshCw size={16} className={loading ? 'animate-spin' : ''} />
          <span>Sync All</span>
        </button>
      </header>

      <div className="battlecards-layout" style={{ display: 'grid', gridTemplateColumns: 'minmax(250px, 300px) 1fr', gap: '32px', flex: 1, overflow: 'hidden' }}>
        {/* Sidebar: Card List */}
        <div className="battlecards-sidebar" style={{ display: 'flex', flexDirection: 'column', gap: '12px', overflowY: 'auto', paddingRight: '8px' }}>
          <h3 style={{ fontSize: '11px', textTransform: 'uppercase', opacity: 0.5, letterSpacing: '0.1em', marginBottom: '8px', fontWeight: 700 }}>Available Strategies</h3>
          {battlecards.map(card => (
            <motion.button 
              key={card.id}
              whileHover={{ x: 4 }}
              onClick={() => setSelectedId(card.id)}
              className="glass-card"
              style={{ 
                textAlign: 'left', 
                padding: '16px', 
                cursor: 'pointer',
                border: selectedId === card.id 
                  ? '1px solid hsl(var(--primary))' 
                  : '1px solid var(--glass-border)',
                background: selectedId === card.id 
                  ? 'hsla(var(--primary), 0.08)' 
                  : 'var(--glass-bg)',
                width: '100%',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center'
              }}
            >
              <div style={{ overflow: 'hidden' }}>
                <h4 style={{ fontSize: '15px', color: selectedId === card.id ? 'white' : 'hsl(var(--text-dim))', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                  {card.competitor_name}
                </h4>
                <p style={{ fontSize: '11px', opacity: 0.5, marginTop: '4px' }}>
                  v{card.version} • {new Date(card.updated_at).toLocaleDateString()}
                </p>
              </div>
              {selectedId === card.id && <ChevronRight size={16} color="hsl(var(--primary))" />}
            </motion.button>
          ))}
          {!loading && battlecards.length === 0 && (
            <div className="glass-card" style={{ padding: '40px 20px', textAlign: 'center', opacity: 0.5 }}>
              <Zap size={32} style={{ margin: '0 auto 12px' }} />
              <p style={{ fontSize: '14px' }}>Initial generation pending...</p>
            </div>
          )}
        </div>

        {/* Content: Selected Card */}
        {loading && !selectedCard ? (
          <div style={{ 
            flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center', 
            flexDirection: 'column', gap: '20px', color: 'hsl(var(--text-dim))'
          }}>
            <motion.div animate={{ scale: [1, 1.1, 1] }} transition={{ repeat: Infinity, duration: 2 }}>
              <Target size={64} opacity={0.2} />
            </motion.div>
            <p>Analyzing target intelligence...</p>
          </div>
        ) : (
        <div style={{ 
            background: 'var(--glass-bg)', 
            backdropFilter: 'blur(var(--glass-blur))', 
            WebkitBackdropFilter: 'blur(var(--glass-blur))',
            border: '1px solid var(--glass-border)', 
            boxShadow: 'var(--glass-shadow)',
            borderRadius: 'var(--radius-lg)',
            padding: '0', 
            display: 'flex', 
            flexDirection: 'column', 
            overflow: 'hidden' 
        }}>
          {!selectedCard ? (
            <div style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'hsl(var(--text-dim))' }}>
               Select a strategy to begin analysis
            </div>
          ) : (
            <>
              {/* Card Header */}
              <div className="battlecards-detail-header" style={{ padding: '24px 32px', borderBottom: '1px solid var(--glass-border)', background: 'hsla(var(--primary), 0.03)', flexShrink: 0 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                  <div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '8px' }}>
                      <h2 style={{ fontSize: '28px' }}>{selectedCard.competitor_name}</h2>
                      <span className="badge badge-high" style={{ fontSize: '10px' }}>Tactical v{selectedCard.version}</span>
                    </div>
                    <p style={{ fontSize: '14px', color: 'hsl(var(--text-dim))', maxWidth: '600px', lineHeight: '1.6' }}>
                      {content.overview || 'Strategic overview of target competitive landscape and market positioning.'}
                    </p>
                  </div>
                  <div className="battlecards-detail-actions" style={{ display: 'flex', gap: '12px' }}>
                    <Button 
                      className="btn-primary" 
                      style={{ padding: '8px 16px', fontSize: '13px' }}
                      onClick={() => handleExportPDF(selectedCard.id, selectedCard.competitor_name)}
                      icon={ExternalLink}
                      loading={exporting}
                    >
                      Export PDF
                    </Button>
                  </div>
                </div>
              </div>

              {/* Tabs Container */}
              <div className="battlecards-tab-bar" style={{ display: 'flex', background: 'hsla(0, 0%, 100%, 0.02)', padding: '0 32px', borderBottom: '1px solid var(--glass-border)', flexShrink: 0 }}>
                <TabButton id="overview" label="Strategy" icon={Target} />
                <TabButton id="features" label="The Product" icon={ArrowRightLeft} />
                <TabButton id="objections" label="The Deal" icon={MessageSquare} />
                <TabButton id="tactical" label="Tactics" icon={Sword} />
                <TabButton id="insights" label="AI Insights" icon={Brain} />
              </div>

              {/* Tab Content */}
              <div className="battlecards-tab-content" style={{ padding: '32px', overflowY: 'auto', flex: 1 }}>
                <AnimatePresence mode='wait'>
                  {activeTab === 'overview' && (
                    <motion.div 
                      key="overview"
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      exit={{ opacity: 0, y: -10 }}
                      className="data-grid"
                    >
                      {/* Strengths & Weaknesses */}
                      <div className="glass-card" style={{ background: 'hsla(var(--success), 0.02)' }}>
                        <div className="section-header">
                          <div className="section-icon" style={{ background: 'hsla(var(--success), 0.1)', color: 'hsl(var(--success))' }}><Shield size={18} /></div>
                          <h3>Core Strengths</h3>
                        </div>
                        <ul className="item-list">
                          {content.strengths?.map((s, i) => <li key={i}>{s}</li>)}
                          {!content.strengths?.length && <li style={{ opacity: 0.5 }}>Analyzing...</li>}
                        </ul>
                      </div>

                      <div className="glass-card" style={{ background: 'hsla(var(--danger), 0.02)' }}>
                        <div className="section-header">
                          <div className="section-icon" style={{ background: 'hsla(var(--danger), 0.1)', color: 'hsl(var(--danger))' }}><Target size={18} /></div>
                          <h3>Strategic Weaknesses</h3>
                        </div>
                        <ul className="item-list">
                          {content.weaknesses?.map((w, i) => <li key={i}>{w}</li>)}
                          {!content.weaknesses?.length && <li style={{ opacity: 0.5 }}>Analyzing...</li>}
                        </ul>
                      </div>

                      {/* Win Themes */}
                      <div className="glass-card win-theme-card" style={{ gridColumn: '1 / -1' }}>
                        <div className="section-header">
                          <div className="section-icon" style={{ background: 'hsla(var(--success), 0.2)', color: 'hsl(var(--success))' }}><TrendingUp size={18} /></div>
                          <h3>Winning Themes (Key Advantages)</h3>
                        </div>
                        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: '16px' }}>
                          {content.win_themes?.map((theme, i) => (
                            <div key={i} style={{ padding: '16px', background: 'hsla(0, 0%, 100%, 0.05)', borderRadius: '12px', fontSize: '14px', borderLeft: '3px solid hsl(var(--success))' }}>
                              {theme}
                            </div>
                          ))}
                          {!content.win_themes?.length && <p style={{ opacity: 0.5 }}>Identifying value vectors...</p>}
                        </div>
                      </div>
                    </motion.div>
                  )}

                  {activeTab === 'features' && (
                    <motion.div 
                      key="features"
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      className="item-list"
                    >
                      <div className="glass-card" style={{ marginBottom: '24px' }}>
                         <div className="section-header">
                            <div className="section-icon"><DollarSign size={18} /></div>
                            <h3>Pricing Comparison</h3>
                         </div>
                         <div className="pricing-comparison" style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '24px' }}>
                            <div style={{ padding: '20px', background: 'hsla(0,0%,100%,0.03)', borderRadius: '12px' }}>
                               <p style={{ fontSize: '11px', textTransform: 'uppercase', opacity: 0.5, marginBottom: '8px' }}>Their Model</p>
                               <p style={{ fontSize: '15px' }}>{content.pricing_comparison?.their_model || 'Analyzing pricing structure...'}</p>
                            </div>
                            <div style={{ padding: '20px', background: 'hsla(var(--primary), 0.05)', borderRadius: '12px', border: '1px solid hsla(var(--primary), 0.2)' }}>
                               <p style={{ fontSize: '11px', textTransform: 'uppercase', color: 'hsl(var(--primary))', marginBottom: '8px' }}>Our Advantage</p>
                               <p style={{ fontSize: '15px', fontWeight: 600 }}>{content.pricing_comparison?.our_advantage || 'Calculating margin protection...'}</p>
                            </div>
                         </div>
                      </div>

                      <div className="section-header">
                         <div className="section-icon"><ArrowRightLeft size={18} /></div>
                         <h3>Feature Benchmarking</h3>
                      </div>
                      {content.feature_comparison?.map((f, i) => (
                        <div key={i} className="glass-card" style={{ padding: '20px', marginBottom: '12px' }}>
                           <h4 style={{ color: 'white', marginBottom: '16px', fontSize: '16px' }}>{f.feature}</h4>
                           <div className="feature-comparison-grid" style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '32px' }}>
                              <div style={{ fontSize: '13px' }}>
                                 <p style={{ opacity: 0.4, marginBottom: '4px' }}>CompeteAI (Us)</p>
                                 <p>{f.us}</p>
                              </div>
                              <div style={{ fontSize: '13px' }}>
                                 <p style={{ opacity: 0.4, marginBottom: '4px' }}>{selectedCard.competitor_name} (Them)</p>
                                 <p>{f.them}</p>
                              </div>
                           </div>
                           {f.talk_track && (
                            <div style={{ marginTop: '16px', padding: '12px', background: 'hsla(var(--secondary), 0.1)', borderRadius: '8px', borderLeft: '3px solid hsl(var(--secondary))' }}>
                                <p style={{ fontSize: '11px', color: 'hsl(var(--secondary))', fontWeight: 700, textTransform: 'uppercase', marginBottom: '4px' }}>SALES TALK TRACK</p>
                                <p style={{ fontSize: '13px', fontStyle: 'italic' }}>"{f.talk_track}"</p>
                            </div>
                           )}
                        </div>
                      ))}
                      {!content.feature_comparison?.length && <p style={{ opacity: 0.5 }}>Awaiting product deep-dive...</p>}
                    </motion.div>
                  )}

                  {activeTab === 'objections' && (
                    <motion.div 
                      key="objections"
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      className="data-grid"
                    >
                       <div style={{ gridColumn: '1 / -1' }}>
                          <div className="section-header">
                             <div className="section-icon"><MessageSquare size={18} /></div>
                             <h3>Objection Handling</h3>
                          </div>
                           <div className="objections-list" style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
                              {content.objection_handling?.map((o, i) => (
                                <div key={i} className="glass-card objection-card" style={{ padding: '24px' }}>
                                  <div style={{ display: 'flex', gap: '16px' }}>
                                     <div style={{ background: 'hsla(var(--danger), 0.1)', color: 'hsl(var(--danger))', padding: '8px', borderRadius: '8px', height: 'fit-content' }}><AlertTriangle size={16} /></div>
                                     <div>
                                        <p style={{ fontWeight: 700, fontSize: '16px', marginBottom: '8px' }}>{o.objection}</p>
                                        <p style={{ color: 'hsl(var(--text-dim))', lineHeight: '1.6', fontSize: '14px' }}>{o.response}</p>
                                     </div>
                                  </div>
                               </div>
                             ))}
                             {!content.objection_handling?.length && <p style={{ opacity: 0.5 }}>Synthesizing field responses...</p>}
                          </div>
                       </div>
                    </motion.div>
                  )}

                   {activeTab === 'insights' && (
                    <motion.div
                      key="insights"
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                    >
                      <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
                        {insightsLoading ? (
                          <div style={{ textAlign: 'center', padding: '60px 20px', color: 'hsla(0,0%,100%,0.3)', fontSize: 13 }}>
                            <Brain size={32} style={{ opacity: 0.3, margin: '0 auto 12px', display: 'block' }} />
                            Loading insights...
                          </div>
                        ) : winLossInsights.length === 0 ? (
                          <div style={{ textAlign: 'center', padding: '60px 20px', color: 'hsla(0,0%,100%,0.3)', fontSize: 13, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 12 }}>
                            <Lightbulb size={32} style={{ opacity: 0.3 }} />
                            <p>No AI insights for this competitor yet. Log deal outcomes and generate insights on the Win/Loss page.</p>
                          </div>
                        ) : (
                          winLossInsights.map(insight => {
                            const colors = {
                              pattern: { bg: 'rgba(239,68,68,0.06)', border: 'rgba(239,68,68,0.2)', color: '#ef4444' },
                              strategy: { bg: 'rgba(34,197,94,0.06)', border: 'rgba(34,197,94,0.2)', color: '#22c55e' },
                              recommendation: { bg: 'rgba(168,85,247,0.06)', border: 'rgba(168,85,247,0.2)', color: '#a855f7' },
                            }[insight.insight_type] || { bg: 'rgba(168,85,247,0.06)', border: 'rgba(168,85,247,0.2)', color: '#a855f7' }
                            return (
                              <div key={insight.id} style={{ padding: 0, borderRadius: 10, border: '1px solid', borderColor: colors.border, background: colors.bg, overflow: 'hidden' }}>
                                <div style={{ display: 'flex', alignItems: 'center', gap: 6, padding: '12px 14px 0', fontSize: 11, fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.05em', color: colors.color }}>
                                  <BookOpen size={14} />
                                  <span>{insight.insight_type}</span>
                                  <span style={{ opacity: 0.6, marginLeft: 'auto', fontWeight: 500, textTransform: 'none' }}>Based on {insight.source_outcomes_count} outcomes</span>
                                </div>
                                <div style={{ padding: '6px 14px 10px', fontSize: 13, color: 'hsla(0,0%,100%,0.7)', lineHeight: 1.5, whiteSpace: 'pre-wrap' }}>
                                  {insight.content}
                                </div>
                              </div>
                            )
                          })
                        )}
                      </div>
                    </motion.div>
                   )}

                   {activeTab === 'tactical' && (
                    <motion.div 
                      key="tactical"
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}
                    >
                       <div className="kill-shot-card glass-card" style={{ padding: '32px' }}>
                          <div className="section-header">
                             <div className="section-icon" style={{ background: 'hsla(0, 100%, 60%, 0.2)', color: 'white' }}><Sword size={18} /></div>
                             <h3 style={{ color: 'white' }}>Decisive Kill Shots</h3>
                          </div>
                          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
                             {content.kill_shots?.map((ks, i) => (
                               <div key={i} style={{ fontSize: '18px', fontWeight: 600, letterSpacing: '-0.01em', lineHeight: '1.4', padding: '16px', borderLeft: '4px solid white' }}>
                                 {ks}
                               </div>
                             ))}
                             {!content.kill_shots?.length && <p style={{ opacity: 0.8 }}>Calculating terminal arguments...</p>}
                          </div>
                       </div>

                       <div className="glass-card" style={{ background: 'hsla(var(--warning), 0.05)', borderColor: 'hsla(var(--warning), 0.3)' }}>
                          <div className="section-header">
                             <div className="section-icon" style={{ background: 'hsla(var(--warning), 0.2)', color: 'hsl(var(--warning))' }}><AlertTriangle size={18} /></div>
                             <h3 style={{ color: 'hsl(var(--warning))' }}>Strategic Landmines (Questions to Ask)</h3>
                          </div>
                          <ul className="item-list">
                             {content.landmines?.map((lm, i) => (
                               <li key={i} style={{ background: 'transparent', borderColor: 'hsla(var(--warning), 0.1)' }}>
                                 <span style={{ fontWeight: 600, color: 'white' }}>{lm}</span>
                               </li>
                             ))}
                             {!content.landmines?.length && <li style={{ opacity: 0.5 }}>Formulating traps...</li>}
                          </ul>
                       </div>

                       <div className="glass-card">
                          <div className="section-header">
                             <div className="section-icon"><BarChart3 size={18} /></div>
                             <h3>Recent Strategic Moves</h3>
                          </div>
                          <div className="item-list">
                             {content.recent_moves?.map((move, i) => (
                               <div key={i} style={{ padding: '16px', background: 'hsla(0,0%,100%,0.02)', borderRadius: '12px', border: '1px solid var(--glass-border)' }}>
                                  <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
                                     <span className="badge badge-low" style={{ fontSize: '9px' }}>{move.signal_type}</span>
                                     <span style={{ fontSize: '11px', opacity: 0.5 }}>{move.date}</span>
                                  </div>
                                  <p style={{ fontSize: '14px', fontWeight: 600, marginBottom: '4px' }}>{move.summary}</p>
                                  {move.response && <p style={{ fontSize: '13px', color: 'hsl(var(--text-dim))', fontStyle: 'italic' }}>Response: {move.response}</p>}
                               </div>
                             ))}
                             {!content.recent_moves?.length && <p style={{ opacity: 0.5 }}>Monitoring live updates...</p>}
                          </div>
                       </div>
                    </motion.div>
                  )}
                </AnimatePresence>
              </div>

              {/* Footer */}
              <div className="battlecards-footer" style={{ padding: '16px 32px', background: 'hsla(0, 0%, 100%, 0.02)', borderTop: '1px solid var(--glass-border)', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexShrink: 0 }}>
                 <div style={{ display: 'flex', gap: '20px', fontSize: '11px', opacity: 0.5 }}>
                   <span>INTERNAL IDENTIFIER: BC-{selectedCard.id}</span>
                   <span>LAST UPDATED: {new Date(selectedCard.updated_at).toLocaleString()}</span>
                 </div>
                 <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '11px', color: 'hsl(var(--success))' }}>
                    <div className={loading ? 'animate-pulse' : ''} style={{ width: '6px', height: '6px', borderRadius: '50%', background: 'currentColor', boxShadow: '0 0 8px currentColor' }} />
                    {loading ? 'SYNCING LIVE INTELLIGENCE' : 'LIVE INTELLIGENCE ACTIVE'}
                 </div>
              </div>
            </>
          )}
        </div>
        )}
      </div>
    </div>
  )
}
