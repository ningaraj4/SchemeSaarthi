/* ─── Notification Utilities ────────────────────────────────────────────── */

const ICON  = '/vite.svg'   // replace with your own icon if you add one
const CACHE_KEY = 'schemeStatusSnapshot'

/* ── 1. Register Service Worker ─────────────────────────────────────────── */
export async function registerServiceWorker() {
  if (!('serviceWorker' in navigator)) return null
  try {
    const reg = await navigator.serviceWorker.register('/sw.js', { scope: '/' })
    console.log('[YojanaTracker] Service Worker registered', reg.scope)
    return reg
  } catch (err) {
    console.error('[YojanaTracker] SW registration failed', err)
    return null
  }
}

/* ── 2. Permission Helpers ──────────────────────────────────────────────── */
export function notificationsSupported() {
  return 'Notification' in window && 'serviceWorker' in navigator
}

export function currentPermission() {
  if (!notificationsSupported()) return 'unsupported'
  return Notification.permission   // 'default' | 'granted' | 'denied'
}

export async function requestPermission() {
  if (!notificationsSupported()) return 'unsupported'
  return await Notification.requestPermission()
}

/* ── 3. Fire a Notification ─────────────────────────────────────────────── */
export async function fireNotification({ title, body, tag, applyUrl, schemeUrl }) {
  if (Notification.permission !== 'granted') return

  const options = {
    body,
    icon:    ICON,
    badge:   ICON,
    tag:     tag || 'yojana-scheme',
    requireInteraction: true,        // stays until user dismisses
    data:    { applyUrl, schemeUrl },
    actions: [
      { action: 'apply',   title: '📋 View Scheme' },
      { action: 'dismiss', title: 'Dismiss' },
    ],
  }

  // Prefer SW notification (works in background tabs too)
  if ('serviceWorker' in navigator) {
    const reg = await navigator.serviceWorker.ready.catch(() => null)
    if (reg?.showNotification) {
      return reg.showNotification(title, options)
    }
  }

  // Fallback: basic Notification API
  return new Notification(title, options)
}

/* ── 4. Snapshot & Diff — detect status changes ─────────────────────────── */

/** Save a snapshot of current scheme statuses to localStorage */
export function saveStatusSnapshot(schemes) {
  const snap = {}
  schemes.forEach(s => { snap[s.scheme_id] = s.current_status })
  localStorage.setItem(CACHE_KEY, JSON.stringify(snap))
}

/** Load the previous snapshot */
export function loadStatusSnapshot() {
  try { return JSON.parse(localStorage.getItem(CACHE_KEY) || '{}') }
  catch { return {} }
}

/**
 * Compare current schemes to snapshot.
 * Returns list of schemes that transitioned TO "open" and are followed by the user.
 */
export function detectNewlyOpened(schemes, following) {
  const prev = loadStatusSnapshot()
  return schemes.filter(s =>
    following.includes(s.scheme_id) &&
    s.current_status === 'open' &&
    prev[s.scheme_id] !== 'open'      // was NOT open before
  )
}

/**
 * Main entry: check all followed schemes for status changes and
 * fire a native OS notification for each newly-opened one.
 */
export async function checkAndNotifyStatusChanges(schemes, following) {
  if (Notification.permission !== 'granted') return []
  if (!schemes.length || !following.length)  return []

  const newlyOpened = detectNewlyOpened(schemes, following)

  for (const s of newlyOpened) {
    const applyUrl  = s.current_application_url || s.application_url || ''
    const schemeUrl = `/my-schemes`

    await fireNotification({
      title:     `🟢 ${s.scheme_name} is now OPEN!`,
      body:      `Applications are open. ${s.benefits?.slice(0, 80) ?? ''} — Tap to apply.`,
      tag:       `scheme-${s.scheme_id}`,
      applyUrl,
      schemeUrl,
    })
  }

  // Always update snapshot AFTER diffing
  saveStatusSnapshot(schemes)

  return newlyOpened
}
