import React from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Home, Search } from 'lucide-react'

export const NotFound = () => {
  const navigate = useNavigate()

  return (
    <div style={{ 
      minHeight: '100vh', 
      display: 'flex', 
      alignItems: 'center', 
      justifyContent: 'center',
      padding: '20px'
    }}>
      <motion.div 
        className="glass-card" 
        style={{ width: '100%', maxWidth: '500px', padding: '60px 40px', textAlign: 'center' }}
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <div style={{ display: 'flex', justifyContent: 'center', marginBottom: '24px' }}>
          <div style={{ 
            width: '80px', 
            height: '80px', 
            borderRadius: '50%', 
            background: 'hsla(var(--primary), 0.1)', 
            display: 'flex', 
            alignItems: 'center', 
            justifyContent: 'center',
            color: 'hsl(var(--primary))'
          }}>
            <Search size={40} />
          </div>
        </div>
        
        <h1 className="text-gradient" style={{ fontSize: '48px', marginBottom: '16px', lineHeight: 1 }}>404</h1>
        <h2 style={{ fontSize: '24px', marginBottom: '16px', color: 'white' }}>Page Not Found</h2>
        
        <p style={{ color: 'hsl(var(--text-dim))', fontSize: '16px', marginBottom: '40px', lineHeight: 1.5 }}>
          The page you are looking for doesn't exist or has been moved. 
          Please check the URL or navigate back to the dashboard.
        </p>

        <button 
          onClick={() => navigate('/dashboard')}
          className="btn-primary" 
          style={{ width: '100%', height: '48px', justifyContent: 'center' }}
        >
          <Home size={20} />
          <span>Back to Dashboard</span>
        </button>
      </motion.div>
    </div>
  )
}
