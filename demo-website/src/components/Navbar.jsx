import { Link, useLocation, useNavigate } from 'react-router-dom'
import { LayoutDashboard, UserCircle, Bell, Home, ChevronRight, MessageSquare } from 'lucide-react'
import './Navbar.css'

export default function Navbar() {
  const loc = useLocation()
  const navigate = useNavigate()
  
  // We check for token to see if logged in, and profile for display name
  const token = localStorage.getItem('access_token');
  const profile = JSON.parse(localStorage.getItem('userProfile') || 'null')

  const handleLogout = () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('userProfile');
    navigate('/auth');
    window.location.reload();
  };

  const links = [
    { to: '/', label: 'Home', icon: Home },
    { to: '/my-schemes', label: 'My Schemes', icon: LayoutDashboard },
    { to: '/assistant', label: 'AI Assistant', icon: MessageSquare },
    { to: '/notify-me', label: 'Notify Me', icon: Bell },
  ]

  return (
    <nav className="navbar">
      <div className="navbar-inner">
        <Link to="/" className="navbar-brand">
          <div className="brand-icon">🇮🇳</div>
          <span>
            <span className="brand-name">YojanaTracker</span>
            <span className="brand-tag">Welfare Intelligence</span>
          </span>
        </Link>

        <div className="navbar-links">
          {links.map(({ to, label, icon: Icon }) => (
            <Link key={to} to={to} className={`nav-link ${loc.pathname === to ? 'active' : ''}`}>
              <Icon size={15} />
              {label}
            </Link>
          ))}
        </div>

        <div className="navbar-right">
          {token ? (
            <div style={{display: 'flex', gap: '10px', alignItems: 'center'}}>
              <button className="nav-profile-btn" onClick={() => navigate('/profile')} title="Edit Profile">
                <div className="avatar">{(profile?.name || 'U')[0].toUpperCase()}</div>
                <span className="profile-name">{profile?.name?.split(' ')[0] || 'Profile'}</span>
                <ChevronRight size={14} />
              </button>
              <button onClick={handleLogout} className="btn btn-sm" style={{background: 'transparent', border: '1px solid #ccc', color: '#555'}}>
                Logout
              </button>
            </div>
          ) : (
            <Link to="/auth" className="btn btn-primary btn-sm">
              <UserCircle size={15} />
              Log In / Sign Up
            </Link>
          )}
        </div>
      </div>
    </nav>
  )
}
