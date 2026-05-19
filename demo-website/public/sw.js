/* YojanaTracker Service Worker */
const CACHE = 'yojana-v1'

self.addEventListener('install', () => self.skipWaiting())
self.addEventListener('activate', e => e.waitUntil(clients.claim()))

/* Handle notification click */
self.addEventListener('notificationclick', event => {
  event.notification.close()

  const applyUrl  = event.notification.data?.applyUrl
  const schemeUrl = event.notification.data?.schemeUrl || '/my-schemes'

  const target = event.action === 'apply' && applyUrl ? applyUrl : schemeUrl

  event.waitUntil(
    clients.matchAll({ type: 'window', includeUncontrolled: true }).then(list => {
      // If a tab of the app is already open, focus it
      for (const c of list) {
        if (c.url.includes(self.location.origin) && 'focus' in c) {
          c.focus()
          if (!applyUrl || event.action !== 'apply') return
        }
      }
      // Otherwise open a new tab
      if (clients.openWindow) return clients.openWindow(target)
    })
  )
})

/* Handle push events from a future push server */
self.addEventListener('push', event => {
  if (!event.data) return
  const data = event.data.json()
  event.waitUntil(
    self.registration.showNotification(data.title, {
      body:    data.body,
      icon:    '/yojana-icon.png',
      badge:   '/yojana-badge.png',
      tag:     data.tag || 'yojana',
      data:    data.data || {},
      actions: [
        { action: 'apply',   title: '📋 View Scheme' },
        { action: 'dismiss', title: 'Dismiss' },
      ],
    })
  )
})
