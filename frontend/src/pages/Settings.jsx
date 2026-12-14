import React, { useState, useEffect } from 'react'
import ReactDOM from 'react-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { Bell, Mail, MessageSquare, Share2, Shield, User, Key, Activity, TrendingUp,
AlertCircle, Check, Link as LinkIcon, Unplug, Cpu, Zap, Send, Info, Brain, Sparkles, Save,
BotMessageSquare, CheckCircle, XCircle, Hash, Plug, LogOut, RefreshCw, X } from 'lucide-react'
import { NotificationService, AuthService, SlackService } from '../services/api'
import { InstallButton } from '../components/slack/InstallButton'
import { ChannelSubscriptions } from '../components/slack/ChannelSubscriptions'

export const Settings = () => {
  const [preferences, setPreferences] = useState([])
  const [user, setUser] = useState(null)
  const [usage, setUsage] = useState(null)
  const [loading, setLoading] = useState(true)
  const [activeTab, setActiveTab] = useState('intelligence')
  const [toast, setToast] = useState(null)
  const [confirmDialog, setConfirmDialog] = useState(null)
  const [org, setOrg] = useState(null)
  const [savingContext, setSavingContext] = useState(false)
  const [updatingProfile, setUpdatingProfile] = useState(false)
  const [toggling, setToggling] = useState({})
  const [updatingThreshold, setUpdatingThreshold] = useState({})
  const [testingNotification, setTestingNotification] = useState({})
  const [slackWorkspace, setSlackWorkspace] = useState(null)
  const [slackLoading, setSlackLoading] = useState(true)
  const [slackDisconnecting, setSlackDisconnecting] = useState(false)
  const [sendingDigest, setSendingDigest] = useState(false)
  const [slackToast, setSlackToast] = useState(null)

  useEffect(() => {
    const params = new URLSearchParams(window.location.search)
    const status = params.get('slack')
    if (status === 'connected') {
      setSlackToast({ type: 'success', message: 'Slack workspace connected!' })
      window.history.replaceState({}, '', window.location.pathname)
    } else if (status === 'error') {
      setSlackToast({ type: 'error', message: params.get('reason') || 'Failed to connect Slack' })
      window.history.replaceState({}, '', window.location.pathname)
    }
  }, [])

  const handleSendDigest = async () => {
    setSendingDigest(true)
    try {
      const res = await NotificationService.sendDigest()
      showToast(res?.message || 'Digest sent successfully!', 'success')
    } catch {
      showToast('Failed to send digest')
    }
    setSendingDigest(false)
  }

  const showToast = (message, type = 'error') => {
    setToast({ message, type })
    setTimeout(() => setToast(null), 4000)
  }

  useEffect(() => {
    setUser(AuthService.getCurrentUser());
    AuthService.getUsage().then(data => setUsage(data)).catch(err => console.error(err));
    AuthService.getOrganization().then(data => setOrg(data)).catch(err => console.error(err));
    
    SlackService.getWorkspace()
      .then((res) => setSlackWorkspace(res?.data || res || null))
      .catch(() => {})
      .finally(() => setSlackLoading(false))

    Promise.all([
      NotificationService.list()
    ]).then(([prefData]) => {
      setPreferences(prefData.results || prefData)
      setLoading(false)
    }).catch(err => {
      console.error('Settings sync failed', err)
      setLoading(false)
    })
  }, [])

  const handleUpdateContext = async (e) => {
    e.preventDefault()
    setSavingContext(true)
    try {
      await AuthService.updateOrganization({ context_data: org.context_data })
      showToast('Intelligence context updated.', 'success')
    } catch (err) {
      showToast('Failed to update context.')
    } finally {
      setSavingContext(false)
    }
  }

  const handleUpdateProfile = async (e) => {
    e.preventDefault()
    setUpdatingProfile(true)
    try {
      const updatedUser = await AuthService.updateMe({ 
        first_name: user.first_name, 
        last_name: user.last_name 
      })
      setUser(updatedUser)
      showToast('Profile updated successfully.', 'success')
    } catch (err) {
      showToast('Failed to update profile.')
    } finally {
      setUpdatingProfile(false)
    }
  }

  const updateContextField = (field, value) => {
    setOrg(prev => {
      if (!prev) return { context_data: { [field]: value } }
      return {
        ...prev,
        context_data: {
          ...(prev.context_data || {}),
          [field]: value
        }
      }
    })
  }

  const handleToggle = async (id, currentStatus) => {
    if (toggling[id]) return;
    setToggling(prev => ({ ...prev, [id]: true }))
    try {
      await NotificationService.update(id, { is_enabled: !currentStatus })
      setPreferences(preferences.map(p => p.id === id ? { ...p, is_enabled: !currentStatus } : p))
    } catch (err) {
      showToast('Failed to update preference')
    } finally {
      setToggling(prev => ({ ...prev, [id]: false }))
    }
  }

  const handleImpactChange = async (id, val) => {
    if (updatingThreshold[id]) return;
    setUpdatingThreshold(prev => ({ ...prev, [id]: true }))
    try {
      await NotificationService.update(id, { min_impact: val })
      setPreferences(prev => prev.map(p => p.id === id ? { ...p, min_impact: val } : p))
      showToast('Alert threshold updated.', 'success')
    } catch (err) {
      showToast('Failed to update threshold.')
    } finally {
      setUpdatingThreshold(prev => ({ ...prev, [id]: false }))
    }
  }

  const handleTestNotification = async (id) => {
    if (testingNotification[id]) return;
    setTestingNotification(prev => ({ ...prev, [id]: true }))
    try {
      await NotificationService.test(id)
      showToast('Test notification enqueued.', 'success')
    } catch (err) {
      showToast('Failed to send test notification.')
    } finally {
      setTestingNotification(prev => ({ ...prev, [id]: false }))
    }
  }



  return (
    <div className="animate-fade-in">
      <header style={{ marginBottom: '40px' }}>
        <div style={{ marginBottom: '12px' }}>
           <h1 style={{ fontSize: '32px' }}>System <span className="text-gradient">Configuration</span></h1>
        </div>
        <p style={{ color: 'hsl(var(--text-dim))', maxWidth: '600px', lineHeight: '1.6' }}>
          Welcome to your Control Center. Use these settings to calibrate your intelligence pipelines, 
          manage automated notifications, and oversee third-party platform integrations.
        </p>
      </header>

      <div className="settings-tab-bar" style={{ display: 'flex', gap: '8px', marginBottom: '32px', borderBottom: '1px solid var(--glass-border)', paddingBottom: '1px' }}>
        {['intelligence', 'alerts', 'integrations', 'account', 'ai-usage'].map(tab => (
          <button 
            key={tab}
            onClick={() => setActiveTab(tab)}
            style={{ 
              padding: '12px 24px', 
              background: 'none', 
              border: 'none', 
              borderBottom: activeTab === tab ? '2px solid hsl(var(--primary))' : '2px solid transparent',
              color: activeTab === tab ? 'white' : 'hsl(var(--text-dim))',
              cursor: 'pointer',
              fontWeight: 600,
              textTransform: 'capitalize',
              transition: 'all 0.2s'
            }}
          >
            {tab}
          </button>
        ))}
      </div>

      {loading ? (
        <div style={{ 
          display: 'flex', alignItems: 'center', justifyContent: 'center', 
          flexDirection: 'column', gap: '20px', padding: '100px 20px', 
          color: 'hsl(var(--text-dim))' 
        }}>
          <motion.div animate={{ rotate: 360 }} transition={{ repeat: Infinity, duration: 2, ease: "linear" }}>
            <Activity size={48} />
          </motion.div>
          <p style={{ letterSpacing: '0.05em' }}>Syncing configuration...</p>
        </div>
      ) : (
      <div className="settings-content">
        <AnimatePresence mode="wait">
          {activeTab === 'intelligence' && (
            <motion.div 
              key="intelligence"
              initial={{ opacity: 0, x: -10 }} 
              animate={{ opacity: 1, x: 0 }}
              style={{ maxWidth: '800px' }}
            >
              <div className="glass-card" style={{ padding: '32px', marginBottom: '24px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '24px' }}>
                  <div style={{ width: '40px', height: '40px', borderRadius: '10px', background: 'hsla(var(--primary), 0.1)', color: 'hsl(var(--primary))', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                    <Brain size={22} />
                  </div>
                  <div>
                    <h3 style={{ fontSize: '20px', fontWeight: 700 }}>AI Intelligence Context</h3>
                    <p style={{ fontSize: '13px', color: 'hsl(var(--text-dim))' }}>Provide background about your company to help the AI perform smarter analysis.</p>
                  </div>
                </div>

                <form onSubmit={handleUpdateContext}>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
                    <div className="input-group">
                      <label style={{ display: 'block', fontSize: '11px', fontWeight: 700, opacity: 0.5, marginBottom: '8px', textTransform: 'uppercase' }}>Company Description & USP</label>
                      <textarea 
                        value={org?.context_data?.company_description || ''}
                        onChange={(e) => updateContextField('company_description', e.target.value)}
                        placeholder="e.g. We are a B2B SaaS platform for automated warehouse management. Our unique advantage is our proprietary path-finding algorithm..."
                        className="glass-card"
                        style={{ width: '100%', padding: '16px', minHeight: '100px', background: 'rgba(0,0,0,0.2)', border: '1px solid var(--glass-border)', color: 'white', fontSize: '14px', lineHeight: '1.6' }}
                      />
                    </div>

                    <div className="settings-form-grid" style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px' }}>
                      <div className="input-group">
                        <label style={{ display: 'block', fontSize: '11px', fontWeight: 700, opacity: 0.5, marginBottom: '8px', textTransform: 'uppercase' }}>Our Core Features</label>
                        <textarea 
                          value={org?.context_data?.key_features || ''}
                          onChange={(e) => updateContextField('key_features', e.target.value)}
                          placeholder="List your main features..."
                          className="glass-card"
                          style={{ width: '100%', padding: '16px', minHeight: '120px', background: 'rgba(0,0,0,0.2)', border: '1px solid var(--glass-border)', color: 'white', fontSize: '14px' }}
                        />
                      </div>
                      <div className="input-group">
                        <label style={{ display: 'block', fontSize: '11px', fontWeight: 700, opacity: 0.5, marginBottom: '8px', textTransform: 'uppercase' }}>Our Pricing Model</label>
                        <textarea 
                          value={org?.context_data?.pricing_overview || ''}
                          onChange={(e) => updateContextField('pricing_overview', e.target.value)}
                          placeholder="e.g. Starter: $99/mo, Pro: $299/mo (includes API)..."
                          className="glass-card"
                          style={{ width: '100%', padding: '16px', minHeight: '120px', background: 'rgba(0,0,0,0.2)', border: '1px solid var(--glass-border)', color: 'white', fontSize: '14px' }}
                        />
                      </div>
                    </div>

                    <div className="input-group">
                      <label style={{ display: 'block', fontSize: '11px', fontWeight: 700, opacity: 0.5, marginBottom: '8px', textTransform: 'uppercase' }}>Target Audience & Ideal Customer Profile (ICP)</label>
                      <input 
                        type="text"
                        value={org?.context_data?.target_audience || ''}
                        onChange={(e) => updateContextField('target_audience', e.target.value)}
                        placeholder="e.g. Mid-to-large logistics companies in North America"
                        className="glass-card"
                        style={{ width: '100%', padding: '16px', background: 'rgba(0,0,0,0.2)', border: '1px solid var(--glass-border)', color: 'white', fontSize: '14px' }}
                      />
                    </div>

                    <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '8px' }}>
                      <button 
                        type="submit" 
                        disabled={savingContext}
                        className="btn-primary" 
                        style={{ padding: '12px 32px', gap: '10px' }}
                      >
                        {savingContext ? (
                          <Activity className="animate-spin" size={18} />
                        ) : (
                          <Save size={18} />
                        )}
                        <span>{savingContext ? 'Saving...' : 'Update Context'}</span>
                      </button>
                    </div>
                  </div>
                </form>
              </div>

              <div className="glass-card" style={{ padding: '24px', display: 'flex', gap: '16px', background: 'hsla(var(--primary), 0.05)', border: '1px solid hsla(var(--primary), 0.1)' }}>
                <div style={{ color: 'hsl(var(--primary))' }}><Sparkles size={22} /></div>
                <div>
                  <h4 style={{ fontSize: '15px', fontWeight: 700, marginBottom: '6px' }}>AI Tip: Be Specific</h4>
                  <p style={{ fontSize: '13px', color: 'hsl(var(--text-dim))', lineHeight: '1.6' }}>
                    The more details you provide about your own product, the better the AI can identify 
                    true threats versus harmless updates. For example, if you list your pricing, the AI 
                    can flag exactly when a competitor undercuts you.
                  </p>
                </div>
              </div>
            </motion.div>
          )}

          {activeTab === 'alerts' && (
            <motion.div 
              key="alerts"
              initial={{ opacity: 0, x: -10 }} 
              animate={{ opacity: 1, x: 0 }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 }}>
                <h2 style={{ fontSize: 18, fontWeight: 700 }}>Notification Channels</h2>
                <button
                  onClick={handleSendDigest}
                  disabled={sendingDigest}
                  style={{
                    display: 'flex', alignItems: 'center', gap: 6, fontSize: 12, fontWeight: 600,
                    padding: '6px 14px', borderRadius: 20, border: '1px solid hsla(var(--primary), 0.25)',
                    background: sendingDigest ? 'hsla(var(--primary), 0.15)' : 'hsla(var(--primary), 0.08)',
                    color: 'hsl(var(--primary))', cursor: sendingDigest ? 'not-allowed' : 'pointer',
                    opacity: sendingDigest ? 0.6 : 1, transition: 'all 0.2s',
                  }}
                  onMouseEnter={e => { if (!sendingDigest) e.currentTarget.style.background = 'hsla(var(--primary), 0.15)' }}
                  onMouseLeave={e => { if (!sendingDigest) e.currentTarget.style.background = 'hsla(var(--primary), 0.08)' }}
                >
                  <Mail size={13} className={sendingDigest ? 'spin' : ''} />
                  {sendingDigest ? 'Sending...' : 'Send Digest'}
                </button>
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
                {loading ? (
                  <div style={{ textAlign: 'center', padding: '40px', color: 'hsl(var(--text-dim))' }}>
                     <Activity className="animate-pulse" size={40} style={{ margin: '0 auto 16px' }} />
                     <p>Syncing preferences...</p>
                  </div>
                ) : preferences.map(pref => (
                  <div key={pref.id} className="glass-card" style={{ padding: '24px 32px' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                      <div style={{ display: 'flex', gap: '24px', alignItems: 'center' }}>
                        <div style={{ 
                          width: '56px', height: '56px', borderRadius: '16px', 
                          background: pref.is_enabled ? 'hsla(var(--primary), 0.1)' : 'hsla(0, 0%, 100%, 0.05)', 
                          display: 'flex', alignItems: 'center', justifyContent: 'center', 
                          color: pref.is_enabled ? 'hsl(var(--primary))' : 'hsl(var(--text-dim))',
                          border: '1px solid hsla(var(--primary), 0.1)'
                        }}>
                          <Mail size={28} />
                        </div>
                        <div>
                          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                            <h3 style={{ fontSize: '18px', textTransform: 'capitalize', fontWeight: 700 }}>{pref.channel} Channel</h3>
                            <span style={{ 
                              fontSize: '10px', padding: '2px 8px', borderRadius: '10px', 
                              background: pref.is_enabled ? 'hsla(var(--success), 0.1)' : 'hsla(0,0%,100%,0.05)',
                              color: pref.is_enabled ? 'hsl(var(--success))' : 'hsl(var(--text-dim))',
                              textTransform: 'uppercase', fontWeight: 700, letterSpacing: '0.05em'
                            }}>
                              {pref.is_enabled ? 'Active' : 'Disabled'}
                            </span>
                          </div>
                          <p style={{ fontSize: '13px', color: 'hsl(var(--text-dim))', marginTop: '4px' }}>
                            Receive {pref.channel} pings for critical competitive movements.
                          </p>
                        </div>
                      </div>

                      <div 
                        onClick={() => !toggling[pref.id] && handleToggle(pref.id, pref.is_enabled)}
                        style={{ 
                          width: '48px', height: '26px', borderRadius: '13px', 
                          background: pref.is_enabled ? 'hsl(var(--primary))' : 'hsla(0, 0%, 100%, 0.1)', 
                          padding: '4px', cursor: toggling[pref.id] ? 'not-allowed' : 'pointer', transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
                          display: 'flex', alignItems: 'center', position: 'relative',
                          opacity: toggling[pref.id] ? 0.6 : 1
                        }}
                      >
                        <motion.div 
                          animate={{ x: pref.is_enabled ? 22 : 0 }}
                          style={{ width: '18px', height: '18px', borderRadius: '50%', background: 'white', boxShadow: '0 2px 4px rgba(0,0,0,0.2)' }} 
                        />
                      </div>
                    </div>

                    {pref.is_enabled && (
                      <motion.div 
                        initial={{ opacity: 0, height: 0 }}
                        animate={{ opacity: 1, height: 'auto' }}
                        style={{ marginTop: '24px', paddingTop: '24px', borderTop: '1px solid hsla(0,0%,100%,0.05)', display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end' }}
                      >
                        <div style={{ display: 'flex', gap: '40px' }}>
                          <div>
                            <label style={{ display: 'block', fontSize: '11px', fontWeight: 700, opacity: 0.5, marginBottom: '8px', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Minimum Impact Threshold</label>
                            <select 
                              value={pref.min_impact}
                              onChange={(e) => handleImpactChange(pref.id, e.target.value)}
                              disabled={updatingThreshold[pref.id]}
                              className="glass-card"
                              style={{ padding: '8px 16px', fontSize: '14px', borderRadius: '10px', border: '1px solid var(--glass-border)', background: 'hsla(0,0%,100%,0.03)', color: 'white', cursor: updatingThreshold[pref.id] ? 'not-allowed' : 'pointer', opacity: updatingThreshold[pref.id] ? 0.6 : 1 }}
                            >
                              <option value="low">Low (Most Verbose)</option>
                              <option value="medium">Medium (Standard)</option>
                              <option value="high">High (Strategic)</option>
                              <option value="critical">Critical (Major Moves Only)</option>
                            </select>
                          </div>
                        </div>

                        <button 
                          onClick={() => handleTestNotification(pref.id)}
                          disabled={testingNotification[pref.id]}
                          className="btn-primary"
                          style={{ padding: '8px 16px', fontSize: '12px', background: 'hsla(var(--primary), 0.1)', border: '1px solid hsla(var(--primary), 0.2)', color: 'hsl(var(--primary))', opacity: testingNotification[pref.id] ? 0.6 : 1, cursor: testingNotification[pref.id] ? 'not-allowed' : 'pointer' }}
                        >
                          <Send size={14} className={testingNotification[pref.id] ? 'animate-spin' : ''} />
                          <span>{testingNotification[pref.id] ? 'Sending...' : 'Send Test Ping'}</span>
                        </button>
                      </motion.div>
                    )}
                  </div>
                ))}

                <div className="glass-card" style={{ padding: '24px', display: 'flex', gap: '16px', background: 'hsla(var(--primary), 0.03)', border: '1px solid hsla(var(--primary), 0.1)' }}>
                  <div style={{ color: 'hsl(var(--primary))', marginTop: '2px' }}><Info size={20} /></div>
                  <div>
                    <h4 style={{ fontSize: '14px', fontWeight: 700, marginBottom: '4px' }}>How filters work</h4>
                    <p style={{ fontSize: '13px', color: 'hsl(var(--text-dim))', lineHeight: '1.5' }}>
                      CompeteAI's intelligence engine scores every signal. If a signal's impact is lower than your 
                      threshold, you won't receive an external ping, but the signal will still appear in your dashboard feed.
                    </p>
                  </div>
                </div>
              </div>
            </motion.div>
          )}

          {activeTab === 'integrations' && (
            <motion.div key="integrations" initial={{ opacity: 0, x: -10 }} animate={{ opacity: 1, x: 0 }}>
              <AnimatePresence>
                {slackToast && (
                  <motion.div
                    className={`slack-toast slack-toast-${slackToast.type}`}
                    initial={{ opacity: 0, y: -16 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: -8 }}
                  >
                    <span>{slackToast.message}</span>
                    <button className="slack-toast-dismiss" onClick={() => setSlackToast(null)}>
                      <X size={14} />
                    </button>
                  </motion.div>
                )}
              </AnimatePresence>
              <div className="slack-integration-card">
                <div className="slack-card-bg" />
                <div className="slack-card-header">
                  <div className="slack-card-icon">
                    <BotMessageSquare size={22} />
                  </div>
                  <div>
                    <h3>Slack Workspace</h3>
                    <p>Connect CompeteAI to your Slack workspace for real-time notifications</p>
                  </div>
                </div>

                {slackLoading ? (
                  <div className="slack-loading" style={{ padding: '32px' }}>
                    <div className="slack-loading-ring" />
                    <span>Loading...</span>
                  </div>
                ) : slackWorkspace ? (
                  <div className="slack-body">
                    <div className="slack-status-banner">
                      <div className="slack-status-banner-left">
                        <span className="slack-status-dot connected" />
                        <div>
                          <strong>Connected</strong>
                          <span>{slackWorkspace.team_name}</span>
                        </div>
                      </div>
                      <span className="slack-status-pill connected">
                        <CheckCircle size={12} />
                        Active
                      </span>
                    </div>

                    <div className="slack-details-grid">
                      <div className="slack-detail-tile">
                        <div className="slack-detail-tile-icon" style={{ background: 'hsla(260, 100%, 70%, 0.1)', color: 'hsl(260, 100%, 70%)' }}>
                          <Hash size={14} />
                        </div>
                        <div>
                          <div className="slack-detail-tile-label">Workspace</div>
                          <div className="slack-detail-tile-value">{slackWorkspace.team_name}</div>
                        </div>
                      </div>
                      <div className="slack-detail-tile">
                        <div className="slack-detail-tile-icon" style={{ background: 'hsla(190, 80%, 50%, 0.1)', color: 'hsl(190, 80%, 50%)' }}>
                          <Plug size={14} />
                        </div>
                        <div>
                          <div className="slack-detail-tile-label">Status</div>
                          <div className="slack-detail-tile-value">Receiving notifications</div>
                        </div>
                      </div>
                    </div>

                    <button
                      className="slack-disconnect-btn"
                      onClick={async () => {
                        setSlackDisconnecting(true)
                        try { await SlackService.disconnectWorkspace(); setSlackWorkspace(null) } catch {}
                        setSlackDisconnecting(false)
                      }}
                      disabled={slackDisconnecting}
                    >
                      {slackDisconnecting ? <RefreshCw size={14} className="spin" /> : <LogOut size={14} />}
                      {slackDisconnecting ? 'Disconnecting...' : 'Disconnect Slack'}
                    </button>
                  </div>
                ) : (
                  <div className="slack-body">
                    <div className="slack-status-banner">
                      <div className="slack-status-banner-left">
                        <span className="slack-status-dot disconnected" />
                        <div>
                          <strong>Not Connected</strong>
                          <span>Install the app to get started</span>
                        </div>
                      </div>
                      <span className="slack-status-pill disconnected">
                        <XCircle size={12} />
                        Offline
                      </span>
                    </div>

                    <div className="slack-benefits">
                      <div className="slack-benefit">
                        <Bell size={16} />
                        <div>
                          <strong>Signal Alerts</strong>
                          <span>Real-time HIGH/CRITICAL competitive move notifications</span>
                        </div>
                      </div>
                      <div className="slack-benefit">
                        <RefreshCw size={16} />
                        <div>
                          <strong>Daily Pulse</strong>
                          <span>Morning briefings and weekly digest summaries</span>
                        </div>
                      </div>
                    </div>

                    <InstallButton />
                  </div>
                )}
              </div>

              <AnimatePresence>
                {slackWorkspace && (
                  <motion.div key="subs" initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }}>
                    <ChannelSubscriptions />
                  </motion.div>
                )}
              </AnimatePresence>
            </motion.div>
          )}

          {activeTab === 'account' && (
             <motion.div 
               key="project"
               initial={{ opacity: 0, x: -10 }} 
               animate={{ opacity: 1, x: 0 }}
               className="glass-card"
               style={{ padding: '32px', maxWidth: '600px' }}
             >
                 <h3 style={{ marginBottom: '24px' }}>Account Profile</h3>
                 <form onSubmit={handleUpdateProfile} style={{ marginBottom: '40px' }}>
                     <div className="settings-form-grid" style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px', marginBottom: '20px' }}>
                        <div className="form-group">
                           <label style={{ display: 'block', fontSize: '11px', fontWeight: 700, opacity: 0.5, marginBottom: '8px', textTransform: 'uppercase' }}>First Name</label>
                          <input 
                            value={user?.first_name || ''} 
                            onChange={(e) => setUser(prev => prev ? {...prev, first_name: e.target.value} : {first_name: e.target.value})}
                            className="glass-card" 
                            style={{ width: '100%', padding: '12px', background: 'rgba(0,0,0,0.2)', border: '1px solid var(--glass-border)', color: 'white' }} 
                          />
                       </div>
                       <div className="form-group">
                          <label style={{ display: 'block', fontSize: '11px', fontWeight: 700, opacity: 0.5, marginBottom: '8px', textTransform: 'uppercase' }}>Last Name</label>
                          <input 
                            value={user?.last_name || ''} 
                            onChange={(e) => setUser(prev => prev ? {...prev, last_name: e.target.value} : {last_name: e.target.value})}
                            className="glass-card" 
                            style={{ width: '100%', padding: '12px', background: 'rgba(0,0,0,0.2)', border: '1px solid var(--glass-border)', color: 'white' }} 
                          />
                       </div>
                    </div>
                    <button type="submit" disabled={updatingProfile} className="btn-primary" style={{ padding: '8px 24px', fontSize: '14px', opacity: updatingProfile ? 0.6 : 1, cursor: updatingProfile ? 'not-allowed' : 'pointer' }}>
                       <User size={16} className={updatingProfile ? 'animate-spin' : ''} />
                       <span>{updatingProfile ? 'Updating...' : 'Update Profile'}</span>
                    </button>
                 </form>

                 <h3 style={{ marginBottom: '24px' }}>Organization Details</h3>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
                   <div className="input-group">
                      <label style={{ display: 'block', fontSize: '12px', opacity: 0.6, marginBottom: '8px' }}>USER EMAIL</label>
                      <input readOnly disabled value={user?.email || 'Loading...'} className="glass-card" style={{ width: '100%', padding: '12px', opacity: 0.5, color: 'white' }} />
                   </div>
                   <div className="input-group">
                      <label style={{ display: 'block', fontSize: '12px', opacity: 0.6, marginBottom: '8px' }}>ORGANIZATION NAME</label>
                      <input readOnly disabled value={user?.organization_name || 'Loading...'} className="glass-card" style={{ width: '100%', padding: '12px', opacity: 0.5, color: 'white' }} />
                   </div>
                   <div className="input-group">
                      <label style={{ display: 'block', fontSize: '12px', opacity: 0.6, marginBottom: '8px' }}>TEAM PLAN</label>
                      <div className="glass-card" style={{ padding: '12px', border: '1px solid hsla(var(--secondary), 0.3)', color: 'hsl(var(--secondary))', fontWeight: 600 }}>Active (Standard)</div>
                   </div>
                </div>
             </motion.div>
          )}
          {activeTab === 'ai-usage' && (
             <motion.div 
               key="ai-usage"
               initial={{ opacity: 0, x: -10 }} 
               animate={{ opacity: 1, x: 0 }}
               className="glass-card"
               style={{ padding: '32px', maxWidth: '800px' }}
             >
                <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '24px' }}>
                  <div style={{ width: '40px', height: '40px', borderRadius: '10px', background: 'hsla(var(--secondary), 0.1)', color: 'hsl(var(--secondary))', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                    <Cpu size={20} />
                  </div>
                  <h3 style={{ fontSize: '20px' }}>AI & Resource Usage</h3>
                </div>

                <div className="settings-usage-grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '20px', marginBottom: '32px' }}>
                  <div className="glass-card" style={{ padding: '20px', background: 'hsla(0, 0%, 100%, 0.02)' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'hsl(var(--text-dim))', marginBottom: '12px' }}>
                       <TrendingUp size={16} /> <span style={{ fontSize: '11px', fontWeight: 700, letterSpacing: '0.05em' }}>COMPETITOR SLOTS</span>
                    </div>
                    <div style={{ display: 'flex', alignItems: 'baseline', gap: '8px' }}>
                      <span style={{ fontSize: '28px', fontWeight: 'bold' }}>{usage?.competitors_used || 0}</span>
                      <span style={{ color: 'hsl(var(--text-dim))', fontSize: '13px' }}>/ {usage?.competitors_limit || 0} tracks</span>
                    </div>
                    <div style={{ height: '4px', background: 'hsla(0,0%,100%,0.1)', borderRadius: '2px', marginTop: '16px', overflow: 'hidden' }}>
                      <div style={{ width: `${Math.min(((usage?.competitors_used || 0) / (usage?.competitors_limit || 1)) * 100, 100)}%`, height: '100%', background: 'hsl(var(--primary))', borderRadius: '2px' }} />
                    </div>
                  </div>

                  <div className="glass-card" style={{ padding: '20px', background: 'hsla(0, 0%, 100%, 0.02)' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'hsl(var(--text-dim))', marginBottom: '12px' }}>
                       <Activity size={16} /> <span style={{ fontSize: '11px', fontWeight: 700, letterSpacing: '0.05em' }}>DAILY AI BUDGET</span>
                    </div>
                    <div style={{ display: 'flex', alignItems: 'baseline', gap: '8px' }}>
                      <span style={{ fontSize: '28px', fontWeight: 'bold' }}>{(usage?.ai_tokens_used || 0).toLocaleString()}</span>
                      <span style={{ color: 'hsl(var(--text-dim))', fontSize: '13px' }}>/ {(usage?.ai_tokens_limit || 0).toLocaleString()} tkn</span>
                    </div>
                    <div style={{ height: '4px', background: 'hsla(0,0%,100%,0.1)', borderRadius: '2px', marginTop: '16px', overflow: 'hidden' }}>
                      <div style={{ width: `${Math.min(((usage?.ai_tokens_used || 0) / (usage?.ai_tokens_limit || 1)) * 100, 100)}%`, height: '100%', background: 'hsl(var(--secondary))', borderRadius: '2px' }} />
                    </div>
                  </div>

                  <div className="glass-card" style={{ padding: '20px', background: 'hsla(0, 0%, 100%, 0.02)' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'hsl(var(--text-dim))', marginBottom: '12px' }}>
                       <Cpu size={16} /> <span style={{ fontSize: '11px', fontWeight: 700, letterSpacing: '0.05em' }}>MONTHLY ALLOWANCE</span>
                    </div>
                    <div style={{ display: 'flex', alignItems: 'baseline', gap: '8px' }}>
                      <span style={{ fontSize: '28px', fontWeight: 'bold' }}>{(usage?.ai_tokens_monthly_used / 1000).toFixed(1)}k</span>
                      <span style={{ color: 'hsl(var(--text-dim))', fontSize: '13px' }}>/ {(usage?.ai_tokens_monthly_limit / 1000)}k tkn</span>
                    </div>
                    <div style={{ height: '4px', background: 'hsla(0,0%,100%,0.1)', borderRadius: '2px', marginTop: '16px', overflow: 'hidden' }}>
                      <div style={{ width: `${Math.min(((usage?.ai_tokens_monthly_used || 0) / (usage?.ai_tokens_monthly_limit || 1)) * 100, 100)}%`, height: '100%', background: 'white', borderRadius: '2px' }} />
                    </div>
                  </div>
                </div>

                <p style={{ color: 'hsl(var(--text-dim))', fontSize: '14px', lineHeight: '1.6' }}>
                  Your token usage resets on the 1st of every month. Analysis generation uses variable tokens depending on the size of competitor updates.
                </p>
              </motion.div>
          )}
        </AnimatePresence>
      </div>
      )}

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

      {/* Confirmation Modal */}
      <AnimatePresence>
        {confirmDialog && (
          <div style={{ 
            position: 'fixed', 
            top: 0, left: 0, right: 0, bottom: 0, 
            background: 'rgba(0,0,0,0.85)', 
            backdropFilter: 'blur(12px)', 
            display: 'flex', 
            alignItems: 'center', 
            justifyContent: 'center', 
            zIndex: 10000, 
            padding: '24px' 
          }} onClick={() => setConfirmDialog(null)}>
            <motion.div 
              className="glass-card" 
              initial={{ opacity: 0, y: 20, scale: 0.95 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: 20, scale: 0.95 }}
              onClick={e => e.stopPropagation()}
              style={{ width: '100%', maxWidth: '440px', padding: '40px', position: 'relative' }}
            >
              <h2 style={{ fontSize: '24px', marginBottom: '8px' }}>{confirmDialog.title}</h2>
              <p style={{ color: 'hsl(var(--text-dim))', fontSize: '14px', marginBottom: '32px', lineHeight: '1.6' }}>
                {confirmDialog.message}
              </p>
              
              <div style={{ display: 'flex', gap: '12px', marginTop: '12px' }}>
                <button 
                  type="button" 
                  className="nav-link" 
                  style={{ flex: 1, justifyContent: 'center', border: 'none', background: 'hsla(0, 0%, 100%, 0.05)', cursor: 'pointer' }} 
                  onClick={() => setConfirmDialog(null)}
                >
                  Cancel
                </button>
                <button 
                  type="button" 
                  className="btn-danger" 
                  style={{ flex: 1, justifyContent: 'center' }} 
                  onClick={confirmDialog.onConfirm}
                >
                  Disconnect
                </button>
              </div>
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </div>
  )
}
