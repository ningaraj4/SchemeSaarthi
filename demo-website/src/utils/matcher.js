// Port of profile_matcher.py to JavaScript
// Reads from Watchdog feed server (localhost:8010) with fallback to bundled data

import { BUNDLED_SCHEMES } from './bundledSchemes'

const FEED_URL = 'http://localhost:8010/feeds/enriched-schemes'

export async function loadSchemes() {
  try {
    const resp = await fetch(FEED_URL, { signal: AbortSignal.timeout(3000) })
    if (resp.ok) {
      const data = await resp.json()
      return data.schemes || []
    }
  } catch {
    // Feed server not running — use bundled data
  }
  return BUNDLED_SCHEMES
}

function textMatch(userVal, allowed, strictIfMissing = false) {
  if (!allowed || allowed.length === 0) return true
  if (allowed.map(a => a.toLowerCase()).includes('all')) return true
  if (!userVal) return !strictIfMissing // strict: missing value fails; lenient: passes
  return allowed.map(a => a.toLowerCase()).includes(userVal.toLowerCase())
}

function ageMatch(userAge, ageMin, ageMax) {
  if (!userAge) return true
  if (ageMin != null && userAge < ageMin) return false
  if (ageMax != null && userAge > ageMax) return false
  return true
}

function incomeMatch(userIncome, maxIncome) {
  if (maxIncome == null) return true
  if (!userIncome) return true
  return userIncome <= maxIncome
}

export function matchScheme(profile, scheme) {
  const e = scheme.eligibility || {}
  const reasons = []
  const failed = []

  // State
  if (!textMatch(profile.state, e.states)) {
    failed.push(`State '${profile.state}' not eligible`)
  } else {
    reasons.push(`State: ${profile.state || 'Any'}`)
  }

  // Gender
  const genderRequired = e.gender && e.gender !== 'any' ? e.gender : null
  if (genderRequired && profile.gender && profile.gender.toLowerCase() !== genderRequired.toLowerCase()) {
    failed.push(`Scheme is for ${genderRequired} only`)
  } else {
    if (genderRequired) reasons.push(`Gender: ${genderRequired}`)
  }

  // Age
  if (!ageMatch(profile.age, e.age_min, e.age_max)) {
    failed.push(`Age ${profile.age} not in range [${e.age_min ?? '0'}-${e.age_max ?? '∞'}]`)
  } else {
    if (e.age_min || e.age_max) reasons.push(`Age: ${e.age_min ?? 0}–${e.age_max ?? '∞'}`)
  }

  // Income
  if (!incomeMatch(profile.annual_income, e.annual_income_max)) {
    failed.push(`Income ₹${profile.annual_income?.toLocaleString()} exceeds limit ₹${e.annual_income_max?.toLocaleString()}`)
  } else {
    if (e.annual_income_max) reasons.push(`Income ≤ ₹${e.annual_income_max.toLocaleString()}`)
  }

  // Caste
  if (!textMatch(profile.caste, e.caste_categories)) {
    failed.push(`Caste '${profile.caste}' not eligible`)
  } else {
    if (e.caste_categories?.length) reasons.push(`Caste: ${profile.caste || 'Any'}`)
  }

  // Occupation
  const occs = e.occupation_categories || []
  if (occs.length && !occs.map(o => o.toLowerCase()).includes('any')) {
    if (!textMatch(profile.occupation, occs)) {
      failed.push(`Occupation '${profile.occupation}' not eligible`)
    } else {
      reasons.push(`Occupation: ${profile.occupation}`)
    }
  }

  // Education
  if (e.education_levels?.length) {
    if (!textMatch(profile.education, e.education_levels)) {
      failed.push(`Education '${profile.education}' not in required levels`)
    } else {
      reasons.push(`Education: ${profile.education}`)
    }
  }

  // Minority — must have an explicit minority_community AND caste must not be General/EWS
  if (e.minority_categories?.length) {
    const userMinority = profile.minority_community
    const casteIsGeneral = ['general', 'ews'].includes((profile.caste || '').toLowerCase())
    if (casteIsGeneral || !textMatch(userMinority, e.minority_categories, true)) {
      failed.push(`Scheme is only for minority communities (Muslim/Christian/Sikh/Buddhist/Zoroastrian/Jain)`)
    } else {
      reasons.push(`Minority: ${userMinority}`)
    }
  }

  return { eligible: failed.length === 0, reasons, failed }
}

export function getMatchedSchemes(profile, schemes) {
  const matched = []
  for (const scheme of schemes) {
    const { eligible, reasons, failed } = matchScheme(profile, scheme)
    if (!eligible) continue
    matched.push({
      ...scheme,
      matchReasons: reasons,
      missedReasons: failed,
    })
  }
  // Sort: open > unknown > closed
  const order = { open: 0, unknown: 1, closed: 2 }
  return matched.sort((a, b) =>
    (order[a.current_status] ?? 1) - (order[b.current_status] ?? 1)
  )
}

export function calcAge(dob) {
  if (!dob) return null
  const today = new Date()
  const birth = new Date(dob)
  let age = today.getFullYear() - birth.getFullYear()
  const m = today.getMonth() - birth.getMonth()
  if (m < 0 || (m === 0 && today.getDate() < birth.getDate())) age--
  return age
}
