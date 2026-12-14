import React, { useState, useCallback, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { FileText, Loader, AlertCircle, Sparkles, Upload, File, X, Zap, Brain } from 'lucide-react'
import { RfpService } from '../services/api'
import { RfpResult } from '../components/rfp/RfpResult'

const SUGGESTIONS = [
  'Compare our positioning against top competitors',
  'Identify our key differentiators for this RFP',
  'What are the biggest risk factors for winning?',
]

const fadeUp = {
  initial: { opacity: 0, y: 16 },
  animate: { opacity: 1, y: 0 },
  exit: { opacity: 0, y: -8 },
}

export const RfpAssistant = () => {
  const [text, setText] = useState('')
  const [file, setFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [dragging, setDragging] = useState(false)
  const inputRef = useRef(null)

  const canAnalyze = !!(text.trim() || file)
  const showWelcome = !file && !result && !error && !loading

  const handleFileSelected = useCallback((f) => {
    setFile(f)
    if (!f) return
    setText('')
    setResult(null)
    setError(null)
  }, [])

  const handleTextExtracted = useCallback((t) => {
    setText(t)
    setFile(null)
    setResult(null)
    setError(null)
  }, [])

  const processFile = useCallback((f) => {
    const ext = f.name.split('.').pop().toLowerCase()
    if (ext === 'txt') {
      const reader = new FileReader()
      reader.onload = () => handleTextExtracted(reader.result)
      reader.readAsText(f)
    } else {
      handleFileSelected(f)
    }
  }, [handleTextExtracted, handleFileSelected])

  const handleDrop = useCallback((e) => {
    e.preventDefault()
    setDragging(false)
    const f = e.dataTransfer.files[0]
    if (f) processFile(f)
  }, [processFile])

  const handleFileSelect = useCallback((e) => {
    const f = e.target.files[0]
    if (f) processFile(f)
    e.target.value = ''
  }, [processFile])

  const handleAnalyze = async () => {
    if (!canAnalyze) return
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      const res = file ? await RfpService.analyzeFile(file) : await RfpService.analyze(text)
      setResult(res)
    } catch (err) {
      setError(err.response?.data?.data || err.message || 'Analysis failed')
    } finally {
      setLoading(false)
    }
  }

  const clearAll = () => {
    setText('')
    setFile(null)
    setResult(null)
    setError(null)
  }

  return (
    <motion.div className="page-content" initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
      <div className="page-header">
        <div>
          <h1>RFP <span className="text-gradient">Assistant</span></h1>
          <p>Upload an RFP and get AI-powered competitive response suggestions</p>
        </div>
      </div>

      <div className="rfp-container">
        {/* ─── Welcome section ─── */}
        <AnimatePresence mode="wait">
          {showWelcome ? (
            <motion.div key="welcome" {...fadeUp} className="rfp-welcome">
              <div className="rfp-welcome-glow" />
              <div className="rfp-welcome-icon">
                <FileText size={32} />
              </div>
              <h2>Analyze an RFP</h2>
              <p>Upload a PDF, DOCX, or TXT file — or paste the RFP text directly — and get instant competitive analysis powered by AI.</p>

              <div className="rfp-welcome-upload" onClick={() => inputRef.current?.click()}>
                <input ref={inputRef} type="file" accept=".pdf,.docx,.txt" onChange={handleFileSelect} hidden />
                <div className={`rfp-drop-zone ${dragging ? 'drag-over' : ''}`}
                  onDragOver={(e) => { e.preventDefault(); setDragging(true) }}
                  onDragLeave={() => setDragging(false)}
                  onDrop={handleDrop}
                >
                  <Upload size={28} className="rfp-drop-icon" />
                  <span>Drop a file here or click to browse</span>
                  <span className="rfp-drop-hint">Supports PDF, DOCX, TXT</span>
                </div>
              </div>

              <div className="rfp-divider">
                <span>or paste text</span>
              </div>

              <div className="rfp-textarea-wrapper">
                <textarea
                  className="rfp-textarea"
                  placeholder="Paste RFP text here..."
                  value={text}
                  onChange={(e) => setText(e.target.value)}
                  rows={5}
                />
              </div>

              {text.trim() && (
                <button className="btn-primary rfp-analyze-btn" onClick={handleAnalyze} style={{ marginTop: 12, alignSelf: 'center' }}>
                  <Zap size={16} />
                  Analyze
                </button>
              )}

              <div className="rfp-suggestions">
                <span className="rfp-suggestions-label">Quick actions</span>
                <div className="rfp-suggestions-chips">
                  {SUGGESTIONS.map((s, i) => (
                    <button key={i} className="rfp-chip" onClick={() => setText(s)}>
                      <Sparkles size={12} />
                      {s}
                    </button>
                  ))}
                </div>
              </div>
            </motion.div>
          ) : (
            <motion.div key="input" {...fadeUp} className="rfp-input-section">
              {(file || text) && (
                <div className="rfp-input-bar">
                  <div className="rfp-input-bar-info">
                    {file ? (
                      <>
                        <File size={16} />
                        <strong>{file.name}</strong>
                        <span>.{file.name.split('.').pop()}</span>
                      </>
                    ) : (
                      <>
                        <FileText size={16} />
                        <span>RFP text ({text.length} chars)</span>
                      </>
                    )}
                  </div>
                  <div className="rfp-input-bar-actions">
                    <button className="rfp-bar-btn" onClick={clearAll}>Clear</button>
                    <button className="btn-primary rfp-analyze-btn" onClick={handleAnalyze} disabled={loading}>
                      {loading ? <Loader className="spin" size={16} /> : <Zap size={16} />}
                      {loading ? 'Analyzing...' : 'Analyze'}
                    </button>
                  </div>
                </div>
              )}

              {file && !loading && (
                <div className="rfp-file-card">
                  <div className="rfp-file-card-icon">
                    <File size={24} />
                  </div>
                  <div className="rfp-file-card-info">
                    <strong>{file.name}</strong>
                    <span>{(file.size / 1024).toFixed(1)} KB — Click Analyze to process</span>
                  </div>
                  <button className="rfp-file-card-remove" onClick={() => setFile(null)}>
                    <X size={16} />
                  </button>
                </div>
              )}
            </motion.div>
          )}
        </AnimatePresence>

        {/* ─── Loading ─── */}
        <AnimatePresence>
          {loading && (
            <motion.div key="loading" className="rfp-loading" {...fadeUp}>
              <div className="rfp-loading-animation">
                <div className="rfp-loading-ring" />
                <Brain size={28} />
              </div>
              <div className="rfp-loading-text">
                <strong>Analyzing your RFP...</strong>
                <span>Extracting competitors, generating strategies</span>
              </div>
              <div className="rfp-loading-bars">
                {[1, 2, 3].map((i) => (
                  <div key={i} className="rfp-loading-bar" style={{ animationDelay: `${i * 0.2}s` }} />
                ))}
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        {/* ─── Error ─── */}
        <AnimatePresence>
          {error && (
            <motion.div key="error" className="rfp-error" {...fadeUp}>
              <AlertCircle size={16} />
              <span>{error}</span>
              <button className="rfp-error-dismiss" onClick={() => setError(null)}><X size={14} /></button>
            </motion.div>
          )}
        </AnimatePresence>

        {/* ─── Result ─── */}
        <AnimatePresence>
          {result && (
            <motion.div key="result" {...fadeUp}>
              <RfpResult result={result} />
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </motion.div>
  )
}