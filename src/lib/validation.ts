import type { ClaimForm } from '../types'

export type FormErrors = Partial<Record<keyof ClaimForm, string>>

const ISO_DATE = /^\d{4}-\d{2}-\d{2}$/

function parseIsoDate(value: string): Date | null {
  const text = value.trim()
  if (!ISO_DATE.test(text)) return null
  const year = Number(text.slice(0, 4))
  const month = Number(text.slice(5, 7))
  const day = Number(text.slice(8, 10))
  const date = new Date(Date.UTC(year, month - 1, day))
  if (
    date.getUTCFullYear() !== year ||
    date.getUTCMonth() !== month - 1 ||
    date.getUTCDate() !== day
  ) {
    return null
  }
  return date
}

export function inclusiveBillingDays(
  periodStart: string,
  periodEnd: string,
): number | null {
  const start = parseIsoDate(periodStart)
  const end = parseIsoDate(periodEnd)
  if (!start || !end) return null
  return Math.floor((end.getTime() - start.getTime()) / 86_400_000) + 1
}

export function validateClaimForm(form: ClaimForm): FormErrors {
  const errors: FormErrors = {}
  const idError = validateClaimId(form.claimId)
  if (idError) errors.claimId = idError
  const vendor = form.vendor.trim().replace(/\s+/g, ' ')
  if (vendor.length < 2 || vendor.length > 120)
    errors.vendor = 'Vendor must be 2–120 characters.'
  const statusUrl = form.statusUrl.trim()
  if (!statusUrl.startsWith('https://'))
    errors.statusUrl = 'Use a public HTTPS status or incident report URL.'
  else if (statusUrl.length > 400)
    errors.statusUrl = 'URL must be 400 characters or fewer.'
  const requiredUptime = Number(form.requiredUptimeBps)
  if (!Number.isInteger(requiredUptime) || requiredUptime < 1 || requiredUptime > 10000)
    errors.requiredUptimeBps = 'Enter a whole number from 1 to 10,000 basis points.'
  const start = parseIsoDate(form.periodStart)
  const end = parseIsoDate(form.periodEnd)
  if (!start) errors.periodStart = 'Use a valid date in YYYY-MM-DD form.'
  if (!end) errors.periodEnd = 'Use a valid date in YYYY-MM-DD form.'
  if (start && end) {
    const days = inclusiveBillingDays(form.periodStart, form.periodEnd)
    if (days === null || days < 1) {
      errors.periodEnd = 'End date must be on or after the start date.'
    } else if (days > 366) {
      errors.periodEnd = 'Billing interval must be 366 days or fewer.'
    }
  }
  return errors
}

export function validateClaimId(claimId: string): string | null {
  const normalized = claimId.trim()
  if (!normalized) return 'Enter a claim ID to inspect.'
  if (normalized.length < 3 || normalized.length > 64)
    return 'Claim ID must be 3–64 characters.'
  return null
}

export function hasErrors(errors: FormErrors): boolean {
  return Object.keys(errors).length > 0
}
