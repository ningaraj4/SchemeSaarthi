import { Link } from 'react-router-dom'
import { ArrowRight, Shield, Bell, LayoutDashboard, Zap, Database, Lock } from 'lucide-react'
import './Home.css'

const MINISTRIES = [
  { name: 'Agriculture', emoji: '🌾', schemes: 4, color: '#22c55e' },
  { name: 'Social Justice & NSP', emoji: '🎓', schemes: 10, color: '#3b82f6' },
  { name: 'Rural Development', emoji: '🏗️', schemes: 4, color: '#f97316' },
  { name: 'Women & Child', emoji: '👩‍👧', schemes: 4, color: '#ec4899' },
  { name: 'Health & Family', emoji: '🏥', schemes: 4, color: '#a78bfa' },
]

const FEATURES = [
  {
    icon: Shield,
    title: 'Smart Eligibility Matching',
    desc: 'AI-powered matching against your exact profile — state, caste, income, education, age — no more manual searching.',
    color: '#3b82f6',
  },
  {
    icon: Bell,
    title: 'Notify Me When Open',
    desc: 'Follow any scheme. Get instant alerts the moment applications open — never miss a deadline again.',
    color: '#f97316',
  },
  {
    icon: LayoutDashboard,
    title: 'My Schemes Dashboard',
    desc: 'Your personalized dashboard showing every scheme you qualify for, with live open/closed status.',
    color: '#22c55e',
  },
  {
    icon: Zap,
    title: 'Live Ministry Monitoring',
    desc: 'Our Watchdog scrapes 5 ministry websites 24/7 and updates scheme status in real-time.',
    color: '#eab308',
  },
  {
    icon: Database,
    title: '26 Schemes, 5 Ministries',
    desc: 'Complete coverage across Agriculture, Social Justice, Rural Dev, Women & Child, and Health ministries.',
    color: '#a78bfa',
  },
  {
    icon: Lock,
    title: 'Private & Local',
    desc: 'Your profile is stored only on your device. Nothing is sent to any server without your consent.',
    color: '#ec4899',
  },
]

export default function Home() {
  const profile = JSON.parse(localStorage.getItem('userProfile') || 'null')

  return (
    <div className="home-page">
      {/* Hero */}
      <section className="hero">
        <div className="hero-glow" />
        <div className="hero-badge">
          <span className="pulse-dot" />
          Live monitoring across 5 Central Ministries
        </div>
        <h1 className="hero-title">
          Find Every Government Scheme<br />
          <span className="gradient-text">You're Eligible For</span>
        </h1>
        <p className="hero-sub">
          Stop searching. Build your profile once — we match you to the right schemes,
          track application windows, and notify you the moment opportunities open.
        </p>
        <div className="hero-actions">
          <Link to="/profile" className="btn btn-primary btn-lg">
            {profile ? 'Update My Profile' : 'Build My Profile'}
            <ArrowRight size={18} />
          </Link>
          {profile && (
            <Link to="/my-schemes" className="btn btn-outline btn-lg">
              <LayoutDashboard size={18} />
              View My Schemes
            </Link>
          )}
        </div>
        <div className="hero-stats">
          <div className="stat-pill"><span style={{ color: '#22c55e' }}>26</span> Schemes Tracked</div>
          <div className="stat-pill"><span style={{ color: '#3b82f6' }}>5</span> Ministries</div>
          <div className="stat-pill"><span style={{ color: '#f97316' }}>24/7</span> Live Monitoring</div>
          <div className="stat-pill"><span style={{ color: '#a78bfa' }}>Free</span> Forever</div>
        </div>
      </section>

      {/* Ministries */}
      <section className="section">
        <h2 className="section-title">Schemes We Track</h2>
        <p className="section-sub">Live coverage across all 5 Phase-1 Central Ministries</p>
        <div className="ministry-grid">
          {MINISTRIES.map((m) => (
            <div className="ministry-card card" key={m.name} style={{ '--accent': m.color }}>
              <div className="ministry-emoji">{m.emoji}</div>
              <div>
                <div className="ministry-name">{m.name}</div>
                <div className="ministry-count">{m.schemes} schemes tracked</div>
              </div>
              <div className="ministry-dot" />
            </div>
          ))}
        </div>
      </section>

      {/* Features */}
      <section className="section">
        <h2 className="section-title">Why YojanaTracker</h2>
        <p className="section-sub">Built different from every other welfare portal</p>
        <div className="features-grid">
          {FEATURES.map((f) => (
            <div className="feature-card card" key={f.title}>
              <div className="feature-icon" style={{ background: `${f.color}18`, color: f.color }}>
                <f.icon size={22} />
              </div>
              <h3 className="feature-title">{f.title}</h3>
              <p className="feature-desc">{f.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* CTA */}
      <section className="cta-section card">
        <div className="cta-inner">
          <div className="cta-left">
            <h2 className="cta-title">Ready to find your schemes?</h2>
            <p className="cta-sub">Takes 3 minutes. Completely free. Matches you to real government benefits.</p>
          </div>
          <Link to="/profile" className="btn btn-primary btn-lg">
            Get Started <ArrowRight size={18} />
          </Link>
        </div>
      </section>
    </div>
  )
}
