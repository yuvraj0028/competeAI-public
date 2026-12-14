import { NavLink, Link } from 'react-router-dom'
import { LayoutDashboard, Radio, Target, Swords, Settings as SettingsIcon, LogOut, Megaphone, Sparkles, X, Navigation, BarChart3, Trophy, FileText, TrendingUp } from 'lucide-react'
import { AuthService } from '../../services/api'

export const Sidebar = ({ onClose }) => {
  const sections = [
    {
      label: 'Monitor',
      items: [
        { name: 'Dashboard', path: '/dashboard', icon: <LayoutDashboard size={20} /> },
        { name: 'Signals', path: '/signals', icon: <Radio size={20} /> },
        { name: 'Battlecards', path: '/battlecards', icon: <Swords size={20} /> },
      ],
    },
    {
      label: 'Research',
      items: [
        { name: 'Competitors', path: '/competitors', icon: <Target size={20} /> },
        { name: 'Ad Intelligence', path: '/ads', icon: <Megaphone size={20} />, badge: 'Meta' },
        { name: 'Vantage', path: '/chat', icon: <Navigation size={20} /> },
      ],
    },
    {
      label: 'Analyze',
      items: [
        { name: 'Analytics', path: '/analytics', icon: <BarChart3 size={20} /> },
        { name: 'Win/Loss', path: '/win-loss', icon: <Trophy size={20} /> },
        { name: 'Predictions', path: '/predictions', icon: <TrendingUp size={20} /> },
      ],
    },
    {
      label: 'Tools',
      items: [
        { name: 'RFP Assistant', path: '/rfp-assistant', icon: <FileText size={20} /> },
        { name: 'Settings', path: '/settings', icon: <SettingsIcon size={20} /> },
      ],
    },
  ]

  const handleNavClick = () => {
    if (onClose) onClose()
  }

  return (
    <aside className="sidebar" style={{ 
      background: 'rgba(10, 10, 15, 0.7)', 
      backdropFilter: 'blur(20px)', 
      borderRight: '1px solid hsla(var(--primary), 0.1)',
    }}>
      <div className="logo-container" style={{ 
        marginBottom: '60px', 
        padding: '20px 16px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        gap: '12px'
      }}>
        <Link to="/" onClick={onClose} style={{ textDecoration: 'none', display: 'flex', alignItems: 'center', gap: '12px' }}>
          <div style={{ 
            width: '40px', height: '40px', borderRadius: '12px', 
            background: 'linear-gradient(135deg, #a855f7, #06b6d4)', 
            display: 'flex', alignItems: 'center', justifyContent: 'center', 
            boxShadow: '0 0 20px rgba(168, 85, 247, 0.4)',
            animation: 'logoPulse 4s ease-in-out infinite',
          }}>
            <Sparkles size={22} color="white" />
          </div>
          <h2 className="text-gradient" style={{ fontSize: '22px', fontWeight: 800, letterSpacing: '-0.02em' }}>CompeteAI</h2>
        </Link>
        <button className="sidebar-close-btn" onClick={onClose} aria-label="Close sidebar">
          <X size={20} />
        </button>
      </div>

      <nav className="sidebar-nav">
        {sections.map((section) => (
          <div key={section.label}>
            <div className="sidebar-section-label">{section.label}</div>
            {section.items.map((item) => (
              <NavLink 
                key={item.path} 
                to={item.path} 
                onClick={handleNavClick}
                className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
                style={{ 
                  padding: '10px 16px',
                  borderRadius: '10px',
                  fontSize: '14px',
                  fontWeight: 500,
                  display: 'flex',
                  alignItems: 'center',
                  gap: '12px',
                  transition: 'all 0.2s cubic-bezier(0.4, 0, 0.2, 1)'
                }}
              >
                {item.icon}
                <span style={{ flex: 1 }}>{item.name}</span>
                {item.badge && (
                  <span style={{
                    fontSize: '9px', fontWeight: 700, padding: '2px 8px',
                    borderRadius: '10px', background: 'hsla(220, 90%, 60%, 0.15)',
                    color: 'hsl(220, 90%, 70%)', border: '1px solid hsla(220, 90%, 60%, 0.25)',
                    textTransform: 'uppercase', letterSpacing: '0.05em',
                  }}>
                    {item.badge}
                  </span>
                )}
              </NavLink>
            ))}
          </div>
        ))}
      </nav>

      <div className="sidebar-footer" style={{ borderTop: '1px solid var(--glass-border)', paddingTop: '16px' }}>
        <button 
          className="nav-link" 
          onClick={() => AuthService.logout()}
          style={{ width: '100%', border: 'none', background: 'none', cursor: 'pointer', color: 'hsl(var(--danger))' }}
        >
          <LogOut size={20} />
          <span>Logout</span>
        </button>
      </div>
    </aside>
  )
}
