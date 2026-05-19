import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { Bell, BellOff, ExternalLink, Info, UserCircle, BellRing, ShieldCheck, BellOff as BellBlock, Mail, Send } from 'lucide-react'
import { loadSchemes, getMatchedSchemes } from '../utils/matcher'
import {
  notificationsSupported,
  currentPermission,
  requestPermission,
  fireNotification,
} from '../utils/notifications'
import { isEmailConfigured, sendTestEmail } from '../utils/emailNotify'
import './NotifyMe.css'

export default function NotifyMe() {
  const profile = JSON.parse(localStorage.getItem('userProfile') || 'null')
  const [following, setFollowing] = useState(() => JSON.parse(localStorage.getItem('followedSchemes') || '[]'))
  const [allSchemes, setAllSchemes] = useState([])
  const [matched, setMatched] = useState([])
  const [loading, setLoading] = useState(true)
  const [toast, setToast] = useState(null)
  const [notifPerm, setNotifPerm] = useState(() => currentPermission())
  const [requesting, setRequesting] = useState(false)
  const [emailConfigured] = useState(() => isEmailConfigured())
  const [sendingTest, setSendingTest] = useState(false)
  const [testEmailResult, setTestEmailResult] = useState(null) // 'sent' | 'no_email' | 'error'

  useEffect(() => {
    if (!profile) return
    loadSchemes().then(all => {
      setAllSchemes(all)
      setMatched(getMatchedSchemes(profile, all))
      setLoading(false)
    })
  }, [])

  const showToast = (msg, type = 'success') => {
    setToast({ msg, type })
    setTimeout(() => setToast(null), 3000)
  }

  const unfollow = (schemeId, name) => {
    const updated = following.filter(id => id !== schemeId)
    setFollowing(updated)
    localStorage.setItem('followedSchemes', JSON.stringify(updated))
    showToast(`Unfollowed "${name}"`, 'info')
  }

  const handleEnableNotifications = async () => {
    setRequesting(true)
    const result = await requestPermission()
    setNotifPerm(result)
    setRequesting(false)
    if (result === 'granted') {
      showToast('🔔 Notifications enabled! You\'ll be alerted when schemes open.', 'success')
      // Fire a welcome test notification
      await fireNotification({
        title: '✅ YojanaTracker Notifications Active',
        body: `Hi ${profile?.name ?? 'there'}! You'll get notified the moment a followed scheme opens.`,
        tag: 'yojana-welcome',
        schemeUrl: '/my-schemes',
      })
    } else if (result === 'denied') {
      showToast('Notifications blocked. Enable them in browser settings.', 'info')
    }
  }

  const handleTestEmail = async () => {
    if (!profile?.email) {
      setTestEmailResult('no_email')
      showToast('No email in your profile. Please add one in Profile Setup.', 'info')
      return
    }
    setSendingTest(true)
    // Use a real followed scheme, or first matched scheme, so email shows actual data
    const exampleScheme = followedSchemes[0] || matched[0] || null
    const res = await sendTestEmail(profile, exampleScheme)
    setSendingTest(false)
    if (res.success) {
      setTestEmailResult('sent')
      showToast(`✅ Test email sent to ${profile.email}!`, 'success')
    } else if (res.reason === 'not_configured') {
      setTestEmailResult('error')
      showToast('EmailJS keys not set in .env.local — see setup steps below.', 'info')
    } else {
      setTestEmailResult('error')
      showToast('Email send failed. Check console for details.', 'info')
    }
  }

  const follow = (schemeId, name) => {
    const updated = [...following, schemeId]
    setFollowing(updated)
    localStorage.setItem('followedSchemes', JSON.stringify(updated))
    showToast(`You'll be notified when "${name}" opens!`)
  }

  const followedSchemes = matched.filter(s => following.includes(s.scheme_id))
  const closedNotFollowed = matched.filter(s => s.current_status !== 'open' && !following.includes(s.scheme_id))

  if (!profile) {
    return (
      <div className="page">
        <div style={{ display:'flex', flexDirection:'column', alignItems:'center', gap:16, padding:'80px 40px', textAlign:'center' }}>
          <UserCircle size={64} strokeWidth={1} color="var(--text3)" />
          <h2 style={{ fontSize:20, fontWeight:700 }}>Profile Not Set Up</h2>
          <p style={{ color:'var(--text2)', fontSize:14 }}>Create your profile first to see schemes you can follow.</p>
          <Link to="/profile" className="btn btn-primary btn-lg">Build My Profile</Link>
        </div>
      </div>
    )
  }

  return (
    <div className="page notify-page">
      <h1 className="section-title">Notify Me</h1>
      <p className="section-sub">
        Follow schemes that are currently closed. We'll alert you the moment applications open.
      </p>

      {/* ── Email Notifications Card ────────────────────────────── */}
      <div className={`notif-banner card ${
        emailConfigured ? 'notif-granted'
        : !profile?.email ? 'notif-denied'
        : 'notif-default'
      }`}>
        <div className="notif-banner-icon">
          <Mail size={22} />
        </div>
        <div className="notif-banner-body">
          <div className="notif-banner-title">
            {emailConfigured
              ? '📧 Email Notifications Configured'
              : !profile?.email
              ? '📧 Add Email to Get Notified'
              : '📧 Email Notifications — Setup Required'}
          </div>
          <div className="notif-banner-desc">
            {emailConfigured && profile?.email && (
              <>Email alerts will be sent to <strong>{profile.email}</strong> when a followed scheme opens.
              {' '}<Link to="/profile" style={{ color: 'var(--blue2)' }}>Change email →</Link></>
            )}
            {emailConfigured && !profile?.email && (
              <>EmailJS is configured but your profile has no email address.
              {' '}<Link to="/profile" style={{ color: 'var(--blue2)' }}>Add your email →</Link></>
            )}
            {!emailConfigured && (
              <>To enable email alerts, sign up at{' '}
                <a href="https://www.emailjs.com" target="_blank" rel="noopener noreferrer"
                   style={{ color: 'var(--blue2)' }}>emailjs.com</a>{' '}
                (free — 200 emails/month) and paste your keys into the{' '}
                <code style={{ background:'var(--glass2)',padding:'1px 6px',borderRadius:4,
                               fontSize:11 }}>.env.local</code> file.
              </>
            )}
          </div>
          <div style={{ display:'flex', gap:8, flexWrap:'wrap', marginTop:4 }}>
            {emailConfigured && profile?.email && (
              <button
                className="btn btn-sm notif-enable-btn"
                style={{ background:'rgba(34,197,94,0.12)', color:'var(--green)',
                         border:'1px solid rgba(34,197,94,0.3)' }}
                onClick={handleTestEmail}
                disabled={sendingTest}
              >
                <Send size={13} />
                {sendingTest ? 'Sending…'
                  : testEmailResult === 'sent' ? '✅ Email Sent!'
                  : 'Send Test Email'}
              </button>
            )}
            {!profile?.email && (
              <Link to="/profile" className="btn btn-primary btn-sm notif-enable-btn">
                Add Email to Profile
              </Link>
            )}
          </div>
        </div>
      </div>

      {/* ── Browser Push Notifications Banner ───────────────────── */}
      {notificationsSupported() && (
        <div className={`notif-banner card ${
          notifPerm === 'granted' ? 'notif-granted'
          : notifPerm === 'denied'  ? 'notif-denied'
          : 'notif-default'
        }`}>
          <div className="notif-banner-icon">
            {notifPerm === 'granted' ? <ShieldCheck size={22} /> :
             notifPerm === 'denied'  ? <BellBlock size={22} /> :
             <BellRing size={22} />}
          </div>
          <div className="notif-banner-body">
            {notifPerm === 'granted' && (
              <>
                <div className="notif-banner-title">🟢 Notifications are ON</div>
                <div className="notif-banner-desc">
                  You'll get a native OS notification the moment any followed scheme opens — even when this tab is in the background.
                </div>
              </>
            )}
            {notifPerm === 'denied' && (
              <>
                <div className="notif-banner-title">🔴 Notifications are Blocked</div>
                <div className="notif-banner-desc">
                  You blocked notifications for this site. To fix: click the 🔒 lock icon in your browser address bar → Notifications → Allow.
                </div>
              </>
            )}
            {notifPerm === 'default' && (
              <>
                <div className="notif-banner-title">Enable Browser Notifications</div>
                <div className="notif-banner-desc">
                  Get an instant OS alert when any scheme you're following opens for applications. Works even when the tab is in the background.
                </div>
                <button
                  className="btn btn-primary btn-sm notif-enable-btn"
                  onClick={handleEnableNotifications}
                  disabled={requesting}
                >
                  <BellRing size={14} />
                  {requesting ? 'Requesting…' : 'Enable Notifications'}
                </button>
              </>
            )}
          </div>
        </div>
      )}

      {/* How it works */}
      <div className="how-it-works card">
        <div className="hiw-icon"><Bell size={20} /></div>
        <div>
          <div className="hiw-title">How Notifications Work</div>
          <div className="hiw-desc">
            Our Watchdog scrapes 5 ministry websites every 3 hours. When a scheme's application window opens,
            all users who followed that scheme get notified immediately. You can follow any scheme — open or closed.
          </div>
        </div>
      </div>

      {/* Currently Following */}
      <section className="notify-section">
        <div className="notify-section-header">
          <h2 className="subsection-title">
            <Bell size={18} style={{ color: 'var(--saffron)' }} />
            Currently Following
            <span className="count-tag">{followedSchemes.length}</span>
          </h2>
        </div>

        {loading && <div style={{ color:'var(--text2)', fontSize:14, padding:'20px 0' }}>Loading your followed schemes...</div>}

        {!loading && followedSchemes.length === 0 && (
          <div className="empty-follow card">
            <BellOff size={32} strokeWidth={1} color="var(--text3)" />
            <p>You're not following any schemes yet.</p>
            <p style={{ fontSize:12, color:'var(--text3)' }}>Follow schemes below to get notified when they open.</p>
          </div>
        )}

        {!loading && followedSchemes.length > 0 && (
          <div className="notify-list">
            {followedSchemes.map(s => (
              <div key={s.scheme_id} className={`notify-item card ${s.current_status}`}>
                <div className="notify-item-left">
                  <div className="notify-ministry">{s.ministry?.replace('Ministry of ', '')}</div>
                  <div className="notify-name">{s.scheme_name}</div>
                  {s.benefits && <div className="notify-benefit">{s.benefits.slice(0, 100)}...</div>}
                  <div className="notify-status-row">
                    <span className={`badge badge-${s.current_status === 'open' ? 'open' : s.current_status === 'closed' ? 'closed' : 'unknown'}`}>
                      {s.current_status === 'open' ? '● Open Now' : s.current_status === 'closed' ? '● Closed' : '● Status Unknown'}
                    </span>
                    {s.current_status === 'open' && (
                      <span className="open-alert">Application is open! Apply now.</span>
                    )}
                  </div>
                </div>
                <div className="notify-item-actions">
                  {s.current_status === 'open' && (
                    <a href={s.current_application_url || s.application_url} target="_blank" rel="noopener noreferrer" className="btn btn-primary btn-sm">
                      Apply <ExternalLink size={12} />
                    </a>
                  )}
                  <button className="btn btn-sm btn-ghost" onClick={() => unfollow(s.scheme_id, s.scheme_name)}>
                    <BellOff size={13} /> Unfollow
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Eligible but not following */}
      {!loading && closedNotFollowed.length > 0 && (
        <section className="notify-section">
          <h2 className="subsection-title">
            <Info size={18} style={{ color: 'var(--blue2)' }} />
            Eligible Schemes — Not Following Yet
            <span className="count-tag">{closedNotFollowed.length}</span>
          </h2>
          <p style={{ fontSize:13, color:'var(--text2)', marginBottom:16 }}>
            These schemes match your profile but applications aren't open right now. Follow them to get notified.
          </p>
          <div className="notify-list">
            {closedNotFollowed.map(s => (
              <div key={s.scheme_id} className={`notify-item card ${s.current_status}`}>
                <div className="notify-item-left">
                  <div className="notify-ministry">{s.ministry?.replace('Ministry of ', '')}</div>
                  <div className="notify-name">{s.scheme_name}</div>
                  {s.benefits && <div className="notify-benefit">{s.benefits.slice(0, 100)}...</div>}
                  <div className="notify-status-row">
                    <span className={`badge badge-${s.current_status === 'open' ? 'open' : s.current_status === 'closed' ? 'closed' : 'unknown'}`}>
                      {s.current_status === 'closed' ? '● Closed' : '● Status Unknown'}
                    </span>
                    <span style={{ fontSize:11, color:'var(--text3)' }}>Follow to get notified when it opens</span>
                  </div>
                </div>
                <div className="notify-item-actions">
                  <button className="btn btn-sm btn-notify-follow" onClick={() => follow(s.scheme_id, s.scheme_name)}>
                    <Bell size={13} /> Follow
                  </button>
                </div>
              </div>
            ))}
          </div>
        </section>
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
