import React, { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { LogIn, Mail, Lock, Sparkles } from 'lucide-react'
import { AuthService } from '../services/api'

export const Login = () => {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()
  
  React.useEffect(() => {
    if (AuthService.isAuthenticated()) {
      navigate('/dashboard', { replace: true })
    }
  }, [navigate])

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError('')
    
    try {
      await AuthService.login(email, password)
      navigate('/dashboard')
    } catch (err) {
      const errorMsg = err.response?.data?.error || 'Invalid credentials. Please try again.';
      setError(errorMsg);
      console.error(err);
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="auth-page">
      <motion.div 
        className="glass-card auth-card" 
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
      >
        <div className="auth-header">
          <Link to="/" style={{ textDecoration: 'none', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '12px', marginBottom: '24px' }}>
            <div style={{
              width: '48px', height: '48px', borderRadius: '14px',
              background: 'linear-gradient(135deg, #a855f7, #06b6d4)',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              boxShadow: '0 0 20px rgba(168, 85, 247, 0.4)',
            }}>
              <Sparkles size={24} color="white" />
            </div>
            <h1 style={{ fontSize: '28px', fontWeight: 800, margin: 0, color: 'white' }}>CompeteAI</h1>
          </Link>
          <h2 className="text-gradient">Welcome Back</h2>
          <p>Sign in to CompeteAI Dashboard</p>
        </div>

        <form onSubmit={handleSubmit} className="auth-form">
          <div className="form-group">
            <Mail size={18} className="form-icon" />
            <input 
              type="email" 
              placeholder="Email Address" 
              className="form-input"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </div>

          <div className="form-group">
            <Lock size={18} className="form-icon" />
            <input 
              type="password" 
              placeholder="Password" 
              className="form-input"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
          </div>

          <div style={{ textAlign: 'right', marginTop: '-12px' }}>
            <Link to="/forgot-password" style={{ fontSize: '12px', color: 'hsl(var(--primary))', textDecoration: 'none' }}>
              Forgot Password?
            </Link>
          </div>

          {error && (
            <div className="error-message">
              {error}
              {error.includes('verify your email') && (
                <div style={{ marginTop: '8px' }}>
                  <Link to="/verify-email" state={{ email }} style={{ color: 'hsl(var(--primary))', textDecoration: 'underline' }}>
                    Go to verification page
                  </Link>
                </div>
              )}
            </div>
          )}

          <button 
            type="submit" 
            className="btn-primary" 
            disabled={loading}
            style={{ width: '100%', height: '48px', justifyContent: 'center' }}
          >
            {loading ? 'Signing in...' : (
              <>
                <LogIn size={20} />
                <span>Sign In</span>
              </>
            )}
          </button>
        </form>

        <div className="auth-footer">
          <p>
            Don't have an account? <Link to="/register" className="auth-link">Create one</Link>
          </p>
        </div>
      </motion.div>
    </div>
  )
}
