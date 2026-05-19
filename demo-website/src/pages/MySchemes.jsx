import { useEffect, useState, useMemo } from 'react'
import { Link } from 'react-router-dom'
import { ExternalLink, Bell, BellOff, RefreshCw, AlertCircle, UserCircle } from 'lucide-react'
import { loadSchemes, getMatchedSchemes } from '../utils/matcher'
import { checkAndNotifyStatusChanges } from '../utils/notifications'
import { emailNotifyStatusChanges } from '../utils/emailNotify'
import './MySchemes.css'

const STATUS_LABELS = { open: 'Open', closed: 'Closed', unknown: 'Check Portal' }
const STATUS_BADGE = { open: 'badge-open', closed: 'badge-closed', unknown: 'badge-unknown' }

function SchemeCard({ scheme, onToggleNotify, isFollowing }) {
  const [expandedDocs, setExpandedDocs] = useState(false)
  const status = scheme.current_status || 'unknown'
  const applyUrl = scheme.current_application_url || scheme.application_url

  return (
    <div className={`scheme-card card fade-in ${status}`}>
      <div className="scheme-card-top">
        <div className="scheme-ministry-tag">{scheme.ministry?.replace('Ministry of ', '') || 'Central'}</div>
        <span className={`badge ${STATUS_BADGE[status]}`}>
          <span className="status-dot" />
          {STATUS_LABELS[status]}
        </span>
      </div>

      <h3 className="scheme-name">{scheme.scheme_name}</h3>

      {scheme.benefits && (
        <p className="scheme-benefits">{scheme.benefits.slice(0, 130)}{scheme.benefits.length > 130 ? '...' : ''}</p>
      )}

      <div className="scheme-tags">
        {scheme.matchReasons?.slice(0, 3).map(r => (
          <span key={r} className="scheme-tag">{r}</span>
        ))}
      </div>

      {scheme.documents_required?.length > 0 && (
        <div className="scheme-docs">
          <span className="docs-label">Docs needed:</span>
          {(expandedDocs ? scheme.documents_required : scheme.documents_required.slice(0, 3)).map(d => (
            <span key={d} className="doc-chip">{d}</span>
          ))}
          {scheme.documents_required.length > 3 && (
            <button
              className="doc-chip muted doc-toggle-btn"
              onClick={() => setExpandedDocs(prev => !prev)}
            >
              {expandedDocs
                ? 'Show less'
                : `+${scheme.documents_required.length - 3} more`}
            </button>
          )}
        </div>
      )}

      <div className="scheme-actions">
        {status === 'open' && applyUrl ? (
          <a href={applyUrl} target="_blank" rel="noopener noreferrer" className="btn btn-primary btn-sm">
            Apply Now <ExternalLink size={13} />
          </a>
        ) : (
          <a href={scheme.detail_url || applyUrl} target="_blank" rel="noopener noreferrer" className="btn btn-ghost btn-sm">
            View Details <ExternalLink size={13} />
          </a>
        )}
        <button
          className={`btn btn-sm ${isFollowing ? 'btn-notify-on' : 'btn-notify-off'}`}
          onClick={() => onToggleNotify(scheme)}
          title={isFollowing ? 'Stop notifications' : 'Notify me when this opens'}
        >
          {isFollowing ? <><BellOff size={13} /> Following</> : <><Bell size={13} /> Notify Me</>}
        </button>
      </div>
    </div>
  )
}

export default function MySchemes() {
  const profile = JSON.parse(localStorage.getItem('userProfile') || 'null')
  const [schemes, setSchemes] = useState([])
  const [loading, setLoading] = useState(true)
  const [liveStatus, setLiveStatus] = useState('bundled')
  const [tab, setTab] = useState('all')
  const [following, setFollowing] = useState(() => JSON.parse(localStorage.getItem('followedSchemes') || '[]'))
  const [toast, setToast] = useState(null)
  const [search, setSearch] = useState('')

  useEffect(() => {
    if (!profile) return
    loadSchemes().then(async all => {
      const matched = getMatchedSchemes(profile, all)
      setSchemes(matched)
      setLoading(false)

      // 1. Browser push notifications (works when tab is open/background)
      await checkAndNotifyStatusChanges(matched, following)

      // 2. Email notifications (real email to user's inbox)
      await emailNotifyStatusChanges(matched, following, profile)

      // Check if we got live data
      fetch('http://localhost:8010/health', { signal: AbortSignal.timeout(1000) })
        .then(r => r.ok && setLiveStatus('live'))
        .catch(() => {})
    })
  }, [])

  const showToast = (msg, type = 'info') => {
    setToast({ msg, type })
    setTimeout(() => setToast(null), 3000)
  }

  const toggleNotify = (scheme) => {
    const isFollowing = following.includes(scheme.scheme_id)
    const updated = isFollowing
      ? following.filter(id => id !== scheme.scheme_id)
      : [...following, scheme.scheme_id]
    setFollowing(updated)
    localStorage.setItem('followedSchemes', JSON.stringify(updated))
    showToast(
      isFollowing
        ? `Stopped following "${scheme.scheme_name}"`
        : `You'll be notified when "${scheme.scheme_name}" opens!`,
      isFollowing ? 'info' : 'success'
    )
  }

  const filtered = useMemo(() => {
    let list = schemes
    if (tab === 'open') list = list.filter(s => s.current_status === 'open')
    if (tab === 'closed') list = list.filter(s => s.current_status === 'closed')
    if (tab === 'following') list = list.filter(s => following.includes(s.scheme_id))
    if (search) list = list.filter(s =>
      s.scheme_name.toLowerCase().includes(search.toLowerCase()) ||
      s.ministry?.toLowerCase().includes(search.toLowerCase())
    )
    return list
  }, [schemes, tab, following, search])

  const counts = {
    all: schemes.length,
    open: schemes.filter(s => s.current_status === 'open').length,
    closed: schemes.filter(s => s.current_status === 'closed').length,
    following: schemes.filter(s => following.includes(s.scheme_id)).length,
  }

  if (!profile) {
    return (
      <div className="page">
        <div className="no-profile-state">
          <UserCircle size={64} strokeWidth={1} color="var(--text3)" />
          <h2>Profile Not Set Up</h2>
          <p>Create your profile first so we can match you to the right government schemes.</p>
          <Link to="/profile" className="btn btn-primary btn-lg">Build My Profile</Link>
        </div>
      </div>
    )
  }

  return (
    <div className="page-wide my-schemes-page">
      {/* Header */}
      <div className="schemes-header">
        <div>
          <h1 className="section-title">
            My Schemes
            <span className="schemes-count-badge">{counts.all}</span>
          </h1>
          <p className="section-sub">
            Schemes matched to <strong>{profile.name}</strong> — {profile.state}, {profile.caste}, {profile.education}
            <span className={`live-indicator ${liveStatus}`}>
              <span className="live-dot" />
              {liveStatus === 'live' ? 'Live data' : 'Cached data'}
            </span>
          </p>
        </div>
        <div className="header-actions">
          <button className="btn btn-ghost btn-sm" onClick={() => window.location.reload()}>
            <RefreshCw size={14} /> Refresh
          </button>
          <Link to="/profile" className="btn btn-outline btn-sm">Edit Profile</Link>
        </div>
      </div>

      {/* Search + Tabs */}
      <div className="schemes-controls">
        <input
          className="search-input"
          placeholder="Search schemes..."
          value={search}
          onChange={e => setSearch(e.target.value)}
        />
        <div className="tabs">
          {[
            { key: 'all', label: `All (${counts.all})` },
            { key: 'open', label: `Open Now (${counts.open})` },
            { key: 'closed', label: `Closed (${counts.closed})` },
            { key: 'following', label: `Following (${counts.following})` },
          ].map(({ key, label }) => (
            <button key={key} className={`tab ${tab === key ? 'active' : ''}`} onClick={() => setTab(key)}>
              {label}
            </button>
          ))}
        </div>
      </div>

      {/* Open schemes banner */}
      {tab === 'all' && counts.open > 0 && (
        <div className="open-banner card">
          <span className="banner-dot" />
          <strong>{counts.open} scheme{counts.open > 1 ? 's are' : ' is'} currently open for applications.</strong>
          <span>Apply before the window closes!</span>
          <button className="btn btn-sm btn-primary" onClick={() => setTab('open')}>View Open Schemes</button>
        </div>
      )}

      {/* Loading */}
      {loading && (
        <div className="loading-state">
          <div className="spinner" />
          <p>Matching your profile to schemes...</p>
        </div>
      )}

      {/* Empty state */}
      {!loading && filtered.length === 0 && (
        <div className="empty-state card">
          <AlertCircle size={40} strokeWidth={1} color="var(--text3)" />
          <h3>No schemes found</h3>
          <p>{tab === 'following' ? "You haven't followed any schemes yet." : "No schemes match the current filter."}</p>
          {tab !== 'all' && <button className="btn btn-ghost" onClick={() => setTab('all')}>Show all schemes</button>}
        </div>
      )}

      {/* Schemes grid */}
      {!loading && filtered.length > 0 && (
        <div className="grid-auto">
          {filtered.map(s => (
            <SchemeCard
              key={s.scheme_id}
              scheme={s}
              isFollowing={following.includes(s.scheme_id)}
              onToggleNotify={toggleNotify}
            />
          ))}
        </div>
      )}

      {/* Toast */}
      {toast && (
        <div className="toast-container">
          <div className={`toast ${toast.type}`}>{toast.msg}</div>
        </div>
      )}
    </div>
  )
}
