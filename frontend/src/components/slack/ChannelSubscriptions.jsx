import React, { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Bell, CalendarRange, TrendingUp, BarChart3, Hash, Trash2, Inbox } from 'lucide-react'
import { SlackService } from '../../services/api'

const TYPE_CONFIG = {
  signal: { icon: Bell, label: 'Signal Alerts', desc: 'High-impact signals as they are detected', color: '#E01E5A' },
  digest: { icon: CalendarRange, label: 'Weekly Digest', desc: 'Weekly competitive intelligence summary', color: '#36C5F0' },
  prediction: { icon: TrendingUp, label: 'Prediction Alerts', desc: 'High-confidence prediction notifications', color: '#2EB67D' },
  win_loss: { icon: BarChart3, label: 'Win/Loss Insights', desc: 'Win/loss pattern insights', color: '#ECB22E' },
}

export const ChannelSubscriptions = () => {
  const [subscriptions, setSubscriptions] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    SlackService.listSubscriptions()
      .then((res) => {
        const data = res?.data || res || []
        setSubscriptions(Array.isArray(data) ? data : [])
      })
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [])

  const handleToggle = async (id, isActive) => {
    const prev = subscriptions
    setSubscriptions((p) => p.map((s) => (s.id === id ? { ...s, is_active: !isActive } : s)))
    try {
      await SlackService.updateSubscription(id, { is_active: !isActive })
    } catch {
      setSubscriptions(prev)
    }
  }

  const handleDelete = async (id) => {
    const prev = subscriptions
    setSubscriptions((p) => p.filter((s) => s.id !== id))
    try {
      await SlackService.deleteSubscription(id)
    } catch {
      setSubscriptions(prev)
    }
  }

  if (loading) {
    return (
      <div className="slack-subs-card">
        <div className="slack-subs-loading">
          <div className="slack-loading-ring" />
          <span>Loading subscriptions...</span>
        </div>
      </div>
    )
  }

  return (
    <div className="slack-subs-card">
      <div className="slack-subs-card-header">
        <div className="slack-subs-card-header-left">
          <div className="slack-subs-card-icon">
            <Bell size={18} />
          </div>
          <div>
            <h3>Channel Subscriptions</h3>
            <p>{subscriptions.length} active subscription{subscriptions.length !== 1 ? 's' : ''}</p>
          </div>
        </div>
        <span className="slack-subs-count">{subscriptions.length}</span>
      </div>

      <AnimatePresence mode="wait">
        {subscriptions.length === 0 ? (
          <motion.div key="empty" className="slack-subs-empty" initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
            <Inbox size={32} className="slack-subs-empty-icon" />
            <strong>No subscriptions yet</strong>
            <p>After installing the Slack app, configure which channels and notification types you'd like to receive.</p>
          </motion.div>
        ) : (
          <motion.div key="list" className="slack-subs-list" initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
            {subscriptions.map((sub, i) => {
              const config = TYPE_CONFIG[sub.notification_type] || {}
              const TypeIcon = config.icon || Hash
              return (
                <motion.div
                  key={sub.id}
                  className="slack-sub-item"
                  initial={{ opacity: 0, x: -8 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: i * 0.05 }}
                >
                  <div className="slack-sub-item-left">
                    <div className="slack-sub-item-avatar" style={{ background: `${config.color || '#666'}18`, color: config.color || '#666' }}>
                      <TypeIcon size={14} />
                    </div>
                    <div className="slack-sub-item-info">
                      <div className="slack-sub-item-name">
                        <span className="slack-sub-item-hash">#</span>
                        {sub.channel_name}
                      </div>
                      <div className="slack-sub-item-type" style={{ color: config.color || '#666' }}>
                        {config.label || sub.notification_type}
                      </div>
                    </div>
                  </div>
                  <div className="slack-sub-item-right">
                    <label className="slack-toggle">
                      <input
                        type="checkbox"
                        checked={sub.is_active}
                        onChange={() => handleToggle(sub.id, sub.is_active)}
                      />
                      <span className="slack-toggle-slider" />
                    </label>
                    <button className="slack-sub-delete" onClick={() => handleDelete(sub.id)}>
                      <Trash2 size={13} />
                    </button>
                  </div>
                </motion.div>
              )
            })}
          </motion.div>
        )}
      </AnimatePresence>

      <div className="slack-sub-types">
        <div className="slack-sub-types-header">
          <h4>Available Notification Types</h4>
        </div>
        <div className="slack-types-grid">
          {Object.entries(TYPE_CONFIG).map(([key, config]) => {
            const TypeIcon = config.icon
            return (
              <div key={key} className="slack-type-card" style={{ borderColor: `${config.color}15` }}>
                <div className="slack-type-card-icon" style={{ background: `${config.color}15`, color: config.color }}>
                  <TypeIcon size={14} />
                </div>
                <strong>{config.label}</strong>
                <p>{config.desc}</p>
              </div>
            )
          })}
        </div>
      </div>
    </div>
  )
}