import React, { useEffect, useState, useRef, useCallback } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  MessageSquare, Plus, Trash2, Send, Bot, User, Loader2,
  Sparkles, PanelRightOpen, AlertCircle, RefreshCw, WifiOff,
  Zap, ChevronRight, X, Copy, Check, ChevronDown,
  Lightbulb, Navigation
} from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { ChatService } from '../services/api'

const API_URL = (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1')
  ? (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1')
  : '/api/v1'

const AUTO_DISMISS_MS = 6000

const ErrorType = {
  WARNING: 'warning',
  ERROR: 'error',
  INFO: 'info',
}

const suggestions = [
  'What are my competitors doing?',
  'Summarize recent high-impact signals',
  'Compare our top 3 competitors',
  'Find battlecards for our main competitor',
  'What ad campaigns are competitors running?',
]

function MarkdownMessage({ content }) {
  return (
    <ReactMarkdown
      remarkPlugins={[remarkGfm]}
      components={{
        a: ({ href, children }) => (
          <a href={href} target="_blank" rel="noopener noreferrer">{children}</a>
        ),
        code: ({ inline, className, children, ...props }) => {
          if (inline) {
            return <code className="chat-inline-code">{children}</code>
          }
          return (
            <div className="chat-code-block">
              <pre><code className={className} {...props}>{children}</code></pre>
            </div>
          )
        },
        ul: ({ children }) => <ul className="chat-list">{children}</ul>,
        ol: ({ children }) => <ol className="chat-list">{children}</ol>,
      }}
    >
      {content}
    </ReactMarkdown>
  )
}

function CopyButton({ content }) {
  const [copied, setCopied] = useState(false)
  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(content)
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    } catch { /* fallback */ }
  }
  return (
    <button className="chat-copy-btn" onClick={handleCopy} title="Copy response">
      {copied ? <Check size={13} /> : <Copy size={13} />}
    </button>
  )
}

function TypingDots() {
  return (
    <span className="chat-typing-dots">
      <span className="chat-dot" style={{ animationDelay: '0ms' }} />
      <span className="chat-dot" style={{ animationDelay: '200ms' }} />
      <span className="chat-dot" style={{ animationDelay: '400ms' }} />
    </span>
  )
}

const messageVariants = {
  hidden: { opacity: 0, y: 16, scale: 0.97 },
  visible: (i) => ({
    opacity: 1, y: 0, scale: 1,
    transition: { delay: i * 0.04, duration: 0.25, ease: 'easeOut' },
  }),
}

export const Chat = () => {
  const [sessions, setSessions] = useState([])
  const [activeSession, setActiveSession] = useState(null)
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [loadingSessions, setLoadingSessions] = useState(true)
  const [loadingMessages, setLoadingMessages] = useState(false)
  const [sending, setSending] = useState(false)
  const [streamingContent, setStreamingContent] = useState('')
  const [notifications, setNotifications] = useState([])
  const [sidebarOpen, setSidebarOpen] = useState(window.innerWidth > 1024)
  const [deleting, setDeleting] = useState({})
  const [creating, setCreating] = useState(false)
  const [streamFailed, setStreamFailed] = useState(false)
  const [showScrollBtn, setShowScrollBtn] = useState(false)
  const [searchQuery, setSearchQuery] = useState('')
  const messagesEndRef = useRef(null)
  const inputRef = useRef(null)
  const messagesRef = useRef(null)
  const eventSourceRef = useRef(null)
  const isAtBottomRef = useRef(true)

  const addNotification = useCallback((message, type = ErrorType.ERROR) => {
    const id = Date.now()
    setNotifications(prev => [...prev, { id, message, type }])
    setTimeout(() => {
      setNotifications(prev => prev.filter(n => n.id !== id))
    }, AUTO_DISMISS_MS)
  }, [])

  const dismissNotification = (id) => {
    setNotifications(prev => prev.filter(n => n.id !== id))
  }

  const scrollToBottom = useCallback((smooth = true) => {
    messagesEndRef.current?.scrollIntoView({ behavior: smooth ? 'smooth' : 'auto' })
  }, [])

  const handleScroll = useCallback(() => {
    const el = messagesRef.current
    if (!el) return
    const threshold = 100
    isAtBottomRef.current = el.scrollHeight - el.scrollTop - el.clientHeight < threshold
    setShowScrollBtn(!isAtBottomRef.current)
  }, [])

  useEffect(() => {
    if (isAtBottomRef.current) scrollToBottom(true)
  }, [messages, streamingContent, scrollToBottom])

  useEffect(() => { fetchSessions() }, [])

  useEffect(() => {
    if (activeSession) fetchMessages(activeSession.id)
  }, [activeSession])

  const fetchSessions = async () => {
    setLoadingSessions(true)
    try {
      const data = await ChatService.listSessions()
      setSessions(data.results || data || [])
    } catch (err) {
      addNotification(err.message || 'Could not load chat sessions.')
    } finally {
      setLoadingSessions(false)
    }
  }

  const fetchMessages = async (sessionId) => {
    setLoadingMessages(true)
    try {
      const data = await ChatService.getSession(sessionId)
      setMessages(data.messages || [])
      setTimeout(() => scrollToBottom(false), 100)
    } catch (err) {
      addNotification(err.message || 'Failed to load messages.')
      setMessages([])
    } finally {
      setLoadingMessages(false)
    }
  }

  const createSession = async () => {
    setCreating(true)
    try {
      const session = await ChatService.createSession({ title: '' })
      setSessions(prev => [session, ...prev])
      setActiveSession(session)
      setMessages([])
      if (window.innerWidth <= 1024) setSidebarOpen(false)
    } catch (err) {
      addNotification(err.message || 'Could not create a new session.')
    } finally {
      setCreating(false)
    }
  }

  const deleteSession = async (e, id) => {
    e.stopPropagation()
    setDeleting(prev => ({ ...prev, [id]: true }))
    try {
      await ChatService.deleteSession(id)
      setSessions(prev => prev.filter(s => s.id !== id))
      if (activeSession?.id === id) {
        setActiveSession(null)
        setMessages([])
      }
    } catch (err) {
      addNotification(err.message || 'Failed to delete session.')
    } finally {
      setDeleting(prev => ({ ...prev, [id]: false }))
    }
  }

  const sendMessage = async (retryContent) => {
    const content = retryContent || input.trim()
    if (!content || !activeSession || sending) return

    if (eventSourceRef.current) {
      eventSourceRef.current.close()
      eventSourceRef.current = null
    }

    setInput('')
    setSending(true)
    setStreamingContent('')
    setStreamFailed(false)

    const userMsg = { role: 'user', content, id: `temp-${Date.now()}`, created_at: new Date().toISOString() }
    setMessages(prev => [...prev, userMsg])

    const url = `${API_URL}/chat/sessions/${activeSession.id}/stream/?message=${encodeURIComponent(content)}`
    const eventSource = new EventSource(url, { withCredentials: true })
    eventSourceRef.current = eventSource

    let fullContent = ''

    eventSource.onmessage = (event) => {
      try {
        const chunk = JSON.parse(event.data)
        if (chunk.type === 'token') {
          fullContent += chunk.content
          setStreamingContent(fullContent)
        } else if (chunk.type === 'done') {
          const assistantMsg = {
            role: 'assistant',
            content: fullContent,
            id: chunk.message_id || `msg-${Date.now()}`,
            created_at: new Date().toISOString(),
          }
          setMessages(prev => [...prev, assistantMsg])
          setStreamingContent('')
          setSending(false)
          setStreamFailed(false)
          eventSource.close()
          fetchSessions()
        } else if (chunk.type === 'error') {
          addNotification(chunk.message || 'Assistant encountered an error.')
          setStreamingContent('')
          setSending(false)
          setStreamFailed(false)
          eventSource.close()
        }
      } catch { /* skip malformed chunks */ }
    }

    eventSource.onerror = () => {
      eventSource.close()
      if (fullContent) {
        const partialMsg = {
          role: 'assistant',
          content: fullContent + '\n\n*(response incomplete — connection lost)*',
          id: `partial-${Date.now()}`,
          created_at: new Date().toISOString(),
        }
        setMessages(prev => [...prev, partialMsg])
      }
      setStreamingContent('')
      setSending(false)
      setStreamFailed(true)
      addNotification('Connection interrupted. You can retry or check your network.', ErrorType.WARNING)
    }
  }

  const retryLastMessage = () => {
    const lastUserMsg = [...messages].reverse().find(m => m.role === 'user')
    if (lastUserMsg) {
      setMessages(prev => prev.filter(
        m => m.id !== lastUserMsg.id && !m.id?.startsWith('partial-')
      ))
      sendMessage(lastUserMsg.content)
    }
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  const autoResize = (e) => {
    const el = e.target
    el.style.height = 'auto'
    el.style.height = Math.min(el.scrollHeight, 200) + 'px'
  }

  const formatTime = (dateStr) => {
    if (!dateStr) return ''
    try {
      return new Date(dateStr).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    } catch { return '' }
  }

  const formatDate = (dateStr) => {
    if (!dateStr) return ''
    try {
      const d = new Date(dateStr)
      const today = new Date()
      const yesterday = new Date(today)
      yesterday.setDate(yesterday.getDate() - 1)
      if (d.toDateString() === today.toDateString()) return 'Today'
      if (d.toDateString() === yesterday.toDateString()) return 'Yesterday'
      return d.toLocaleDateString([], { month: 'short', day: 'numeric' })
    } catch { return '' }
  }

  return (
    <div className="chat-container">
      <div className="chat-notifications">
        <AnimatePresence>
          {notifications.map(n => (
            <motion.div
              key={n.id}
              initial={{ opacity: 0, x: 60, scale: 0.95 }}
              animate={{ opacity: 1, x: 0, scale: 1 }}
              exit={{ opacity: 0, x: 60, scale: 0.95 }}
              className={`chat-notification chat-notification--${n.type}`}
            >
              <AlertCircle size={16} />
              <span>{n.message}</span>
              <button className="chat-notification-dismiss" onClick={() => dismissNotification(n.id)}>
                <X size={14} />
              </button>
            </motion.div>
          ))}
        </AnimatePresence>
      </div>

      <div className={`chat-layout ${sidebarOpen ? 'sidebar-visible' : 'sidebar-collapsed'}`}>
        <aside className="chat-sidebar">
            <div className="chat-sidebar-header">
              <div className="chat-sidebar-brand">
                <div className="chat-brand-icon">
                  <Navigation size={16} />
                </div>
                <h3>Vantage</h3>
              </div>
              <div className="chat-sidebar-header-actions">
                <button className="chat-sidebar-close" onClick={() => setSidebarOpen(false)} aria-label="Close sidebar">
                  <X size={16} />
                </button>
              </div>
            </div>

          <div className="chat-search-wrapper">
            <input
              className="chat-search-input"
              type="text"
              placeholder="Search conversations..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
            {searchQuery && (
              <button className="chat-search-clear" onClick={() => setSearchQuery('')}>
                <X size={14} />
              </button>
            )}
          </div>

          <div className="chat-session-list">
            {loadingSessions ? (
              <div className="chat-loading-sessions">
                <Loader2 size={24} className="animate-spin" />
                <p>Loading conversations...</p>
              </div>
            ) : sessions.length === 0 ? (
              <div className="chat-empty-sessions">
                <div className="chat-empty-icon">
                  <MessageSquare size={28} />
                </div>
                <p>No conversations yet</p>
                <span className="chat-empty-hint">Start a new chat to begin</span>
              </div>
            ) : (
              (() => {
                const filtered = searchQuery
                  ? sessions.filter(s => (s.title || '').toLowerCase().includes(searchQuery.toLowerCase()))
                  : sessions
                if (filtered.length === 0) {
                  return (
                    <div className="chat-empty-sessions">
                      <div className="chat-empty-icon">
                        <MessageSquare size={28} />
                      </div>
                      <p>No matching conversations</p>
                      <span className="chat-empty-hint">Try a different search term</span>
                    </div>
                  )
                }
                return filtered.map((session, i) => {
                const showDateDivider = i === 0 || formatDate(session.created_at) !== formatDate(filtered[i - 1]?.created_at)
                return (
                  <React.Fragment key={session.id}>
                    {showDateDivider && (
                      <div className="chat-date-divider">{formatDate(session.created_at)}</div>
                    )}
                    <motion.div
                      layout
                      className={`chat-session-item ${activeSession?.id === session.id ? 'active' : ''}`}
                      onClick={() => { setActiveSession(session); if (window.innerWidth <= 1024) setSidebarOpen(false) }}
                    >
                      <div className="chat-session-icon">
                        <MessageSquare size={14} />
                      </div>
                      <div className="chat-session-info">
                        <span className="chat-session-title">
                          {session.title || 'New Chat'}
                        </span>
                        <span className="chat-session-meta">
                          {session.message_count || 0} messages
                        </span>
                      </div>
                      <button
                        className="chat-session-delete"
                        onClick={(e) => deleteSession(e, session.id)}
                        disabled={deleting[session.id]}
                        title="Delete conversation"
                      >
                        {deleting[session.id] ? <Loader2 size={13} className="animate-spin" /> : <Trash2 size={13} />}
                      </button>
                    </motion.div>
                  </React.Fragment>
                )
              })
              })()
            )}
          </div>
        </aside>

        <main className="chat-main">
          <div className="chat-main-toggle">
            <button
              className="chat-toggle-sidebar"
              onClick={() => setSidebarOpen(!sidebarOpen)}
              title="Toggle conversation list"
            >
              <PanelRightOpen size={18} />
            </button>
            <button
              className="btn-primary chat-new-btn"
              onClick={createSession}
              disabled={creating}
              title="New conversation"
            >
              {creating ? <Loader2 size={14} className="animate-spin" /> : <Plus size={14} />}
              <span>New</span>
            </button>
          </div>
          {!activeSession ? (
            <div className="chat-welcome">
              <div className="chat-welcome-glow" />
              <div className="chat-welcome-icon">
                <Navigation size={36} />
              </div>
              <h2>Compete<span className="text-gradient">Vantage</span></h2>
              <p>Your AI analyst for competitive intelligence. Ask about competitors, signals, battlecards, ad campaigns, and market moves.</p>
              <div className="chat-welcome-suggestions">
                <span className="chat-welcome-label">
                  <Lightbulb size={12} />
                  Try asking
                </span>
                <div className="chat-welcome-chips">
                  {suggestions.map((suggestion, i) => (
                    <motion.button
                      key={i}
                      className="chat-chip"
                      whileHover={{ scale: 1.02 }}
                      whileTap={{ scale: 0.97 }}
                      onClick={() => {
                        createSession()
                        setTimeout(() => {
                          setInput(suggestion)
                          inputRef.current?.focus()
                        }, 500)
                      }}
                    >
                      <ChevronRight size={12} />
                      {suggestion}
                    </motion.button>
                  ))}
                </div>
              </div>
            </div>
          ) : (
            <>
              <div className="chat-messages-header">
                <div className="chat-header-info">
                  <span className="chat-header-title">
                    {activeSession.title || 'New Chat'}
                  </span>
                </div>
              </div>

              <div className="chat-messages" ref={messagesRef} onScroll={handleScroll}>
                {loadingMessages ? (
                  <div className="chat-loading-msgs">
                    <Loader2 size={24} className="animate-spin" />
                  </div>
                ) : messages.length === 0 ? (
                  <div className="chat-empty-msgs">
                    <div className="chat-empty-icon-sm">
                      <Sparkles size={24} />
                    </div>
                    <p>Send a message to start the conversation</p>
                  </div>
                ) : (
                  <AnimatePresence initial={false}>
                    {messages.map((msg, idx) => (
                      <motion.div
                        key={msg.id}
                        custom={idx}
                        variants={messageVariants}
                        initial="hidden"
                        animate="visible"
                        className={`chat-message ${msg.role === 'user' ? 'user' : 'assistant'}`}
                      >
                        <div className={`chat-message-avatar ${msg.role === 'user' ? 'user-avatar' : 'assistant-avatar'}`}>
                          {msg.role === 'user' ? <User size={14} /> : <Bot size={14} />}
                        </div>
                        <div className="chat-message-content">
                          <div className={`chat-message-bubble ${msg.role === 'user' ? 'user-bubble' : 'assistant-bubble'}`}>
                            {msg.role === 'assistant' ? (
                              <MarkdownMessage content={msg.content} />
                            ) : (
                              msg.content
                            )}
                          </div>
                          <div className="chat-message-footer">
                            <span className="chat-message-time">
                              {msg.created_at ? formatTime(msg.created_at) : 'just now'}
                            </span>
                            {msg.role === 'assistant' && <CopyButton content={msg.content} />}
                          </div>
                        </div>
                      </motion.div>
                    ))}
                  </AnimatePresence>
                )}

                {streamingContent && (
                  <motion.div
                    initial={{ opacity: 0, y: 16, scale: 0.97 }}
                    animate={{ opacity: 1, y: 0, scale: 1 }}
                    transition={{ duration: 0.25 }}
                    className="chat-message assistant"
                  >
                    <div className="chat-message-avatar assistant-avatar streaming-avatar">
                      <Bot size={14} />
                    </div>
                    <div className="chat-message-content">
                      <div className="chat-message-bubble assistant-bubble streaming-bubble">
                        <MarkdownMessage content={streamingContent} />
                        <span className="chat-cursor">|</span>
                      </div>
                    </div>
                  </motion.div>
                )}

                {sending && !streamingContent && !streamFailed && (
                  <motion.div
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    className="chat-message assistant"
                  >
                    <div className="chat-message-avatar assistant-avatar">
                      <Bot size={14} />
                    </div>
                    <div className="chat-message-content">
                      <div className="chat-message-bubble assistant-bubble loading-bubble">
                        <TypingDots />
                      </div>
                    </div>
                  </motion.div>
                )}

                {streamFailed && !sending && (
                  <motion.div
                    initial={{ opacity: 0, y: 8 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="chat-stream-retry"
                  >
                    <WifiOff size={14} />
                    <span>Connection lost</span>
                    <button className="btn-primary" onClick={retryLastMessage} style={{ padding: '6px 14px', fontSize: '12px' }}>
                      <RefreshCw size={13} />
                      <span>Retry</span>
                    </button>
                  </motion.div>
                )}

                {showScrollBtn && (
                  <button className="chat-scroll-bottom-btn" onClick={() => scrollToBottom(true)}>
                    <ChevronDown size={18} />
                  </button>
                )}

                <div ref={messagesEndRef} />
              </div>

              <div className="chat-input-bar">
                <textarea
                  ref={inputRef}
                  className="chat-input"
                  placeholder="Ask about competitors, signals, battlecards..."
                  value={input}
                  onChange={(e) => { setInput(e.target.value); autoResize(e) }}
                  onKeyDown={handleKeyDown}
                  disabled={sending}
                  rows={1}
                  autoFocus
                />
                <motion.button
                  className="btn-primary chat-send-btn"
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.92 }}
                  onClick={() => sendMessage()}
                  disabled={!input.trim() || sending}
                  title="Send message"
                >
                  {sending ? <Loader2 size={18} className="animate-spin" /> : <Send size={18} />}
                </motion.button>
              </div>
            </>
          )}
        </main>
      </div>
    </div>
  )
}
