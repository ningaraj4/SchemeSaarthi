import emailjs from '@emailjs/browser'
import { detectNewlyOpened, saveStatusSnapshot } from './notifications.js'

/* ── EmailJS Config (from .env.local) ───────────────────────────────────── */
const SERVICE_ID  = import.meta.env.VITE_EMAILJS_SERVICE_ID  || ''
const TEMPLATE_ID = import.meta.env.VITE_EMAILJS_TEMPLATE_ID || ''
const PUBLIC_KEY  = import.meta.env.VITE_EMAILJS_PUBLIC_KEY  || ''

/** Returns true only when all three keys are set in .env.local */
export function isEmailConfigured() {
  return !!(SERVICE_ID && TEMPLATE_ID && PUBLIC_KEY &&
    SERVICE_ID  !== 'your_service_id_here' &&
    TEMPLATE_ID !== 'your_template_id_here' &&
    PUBLIC_KEY  !== 'your_public_key_here')
}

/* ── Send a single scheme-open email ───────────────────────────────────── */
export async function sendSchemeOpenEmail({
  toEmail, toName, schemeName, ministry, benefits, applyUrl,
}) {
  if (!isEmailConfigured()) {
    console.warn('[EmailJS] Keys not configured in .env.local — skipping email.')
    return { success: false, reason: 'not_configured' }
  }
  if (!toEmail) {
    return { success: false, reason: 'no_email_in_profile' }
  }

  const templateParams = {
    to_email:    toEmail,
    to_name:     toName     || 'Valued User',
    scheme_name: schemeName || 'A Government Scheme',
    ministry:    (ministry || 'Government of India').replace('Ministry of ', ''),
    benefits:    (benefits || 'Check the portal for benefit details.').slice(0, 300),
    apply_url:   applyUrl   || 'https://www.india.gov.in',
    app_url:     `${window.location.origin}/my-schemes`,
  }

  try {
    await emailjs.send(SERVICE_ID, TEMPLATE_ID, templateParams, PUBLIC_KEY)
    console.log(`[EmailJS] ✅ Email sent to ${toEmail} for "${schemeName}"`)
    return { success: true }
  } catch (err) {
    console.error('[EmailJS] ❌ Failed:', err)
    return { success: false, reason: err?.text || String(err) }
  }
}

/* ── Send a test / welcome email ────────────────────────────────────────── */
/**
 * @param {object} profile  - user profile from localStorage
 * @param {object|null} scheme - a real matched scheme to preview (optional)
 */
export async function sendTestEmail(profile, scheme = null) {
  return sendSchemeOpenEmail({
    toEmail:    profile.email,
    toName:     profile.name,
    schemeName: scheme?.scheme_name  || 'Pradhan Mantri Awaas Yojana - Gramin',
    ministry:   scheme?.ministry     || 'Ministry of Rural Development',
    benefits:   scheme?.benefits     || 'Financial assistance of Rs.1.20 lakh (plain areas) or Rs.1.30 lakh (hilly areas) for house construction. Additional Rs.12,000 for sanitation.',
    applyUrl:   scheme?.current_application_url || scheme?.application_url
                  || 'https://pmayg.nic.in',
  })
}

/* ── Main: check status changes and email for each newly opened scheme ─── */
export async function emailNotifyStatusChanges(schemes, following, profile) {
  if (!isEmailConfigured() || !profile?.email || !following.length) return []

  const newlyOpened = detectNewlyOpened(schemes, following)
  const results = []

  for (const s of newlyOpened) {
    const res = await sendSchemeOpenEmail({
      toEmail:    profile.email,
      toName:     profile.name,
      schemeName: s.scheme_name,
      ministry:   s.ministry,
      benefits:   s.benefits,
      applyUrl:   s.current_application_url || s.application_url,
    })
    results.push({ scheme: s.scheme_name, ...res })
  }

  // Always update the snapshot so we don't re-notify the same schemes
  saveStatusSnapshot(schemes)
  return results
}
