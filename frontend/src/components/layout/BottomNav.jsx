import { NavLink } from 'react-router-dom'
import { LayoutDashboard, Radio, Target, Swords, Megaphone, Navigation, BarChart3 } from 'lucide-react'

const items = [
  { name: 'Home', path: '/dashboard', icon: <LayoutDashboard size={20} /> },
  { name: 'Analytics', path: '/analytics', icon: <BarChart3 size={20} /> },
  { name: 'Competitors', path: '/competitors', icon: <Target size={20} /> },
  { name: 'Vantage', path: '/chat', icon: <Navigation size={20} /> },
  { name: 'Signals', path: '/signals', icon: <Radio size={20} /> },
]

export const BottomNav = () => {
  return (
    <nav className="bottom-nav">
      {items.map((item) => (
        <NavLink
          key={item.path}
          to={item.path}
          className={({ isActive }) => `bottom-nav-item ${isActive ? 'active' : ''}`}
        >
          {item.icon}
          <span className="bottom-nav-label">{item.name}</span>
        </NavLink>
      ))}
    </nav>
  )
}
