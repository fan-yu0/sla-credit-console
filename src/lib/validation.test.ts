import { describe, expect, it } from 'vitest'
import {
  hasErrors,
  inclusiveBillingDays,
  validateClaimForm,
  validateClaimId,
} from './validation'
import type { ClaimForm } from '../types'

const valid: ClaimForm = {
  claimId: 'nw-2026-11-new',
  vendor: 'Northwind Payments',
  statusUrl: 'https://status.example.com/november',
  requiredUptimeBps: '9990',
  periodStart: '2026-11-01',
  periodEnd: '2026-11-30',
}

describe('validateClaimForm', () => {
  it('accepts a complete form', () => {
    expect(hasErrors(validateClaimForm(valid))).toBe(false)
  })

  it('requires a claim id of at least three characters', () => {
    expect(validateClaimForm({ ...valid, claimId: '   ' }).claimId).toMatch(/Enter/)
    expect(validateClaimForm({ ...valid, claimId: 'ab' }).claimId).toMatch(/3–64/)
  })

  it('rejects non-HTTPS and overlong status urls', () => {
    expect(validateClaimForm({ ...valid, statusUrl: 'http://x.com' }).statusUrl).toMatch(/HTTPS/)
    expect(validateClaimForm({ ...valid, statusUrl: 'https://x.com/' + 'a'.repeat(401) }).statusUrl).toMatch(/400/)
  })

  it('validates vendor length', () => {
    expect(validateClaimForm({ ...valid, vendor: 'A' }).vendor).toMatch(/2–120/)
  })

  it('requires whole-number uptime bps within contract limits', () => {
    expect(validateClaimForm({ ...valid, requiredUptimeBps: '0' }).requiredUptimeBps).toMatch(/1 to 10,000/)
    expect(validateClaimForm({ ...valid, requiredUptimeBps: '10001' }).requiredUptimeBps).toMatch(/1 to 10,000/)
    expect(validateClaimForm({ ...valid, requiredUptimeBps: '99.9' }).requiredUptimeBps).toMatch(/whole/)
  })

  it('validates the billing interval', () => {
    expect(inclusiveBillingDays('2026-11-01', '2026-11-30')).toBe(30)
    expect(inclusiveBillingDays('2028-02-01', '2028-02-29')).toBe(29)
    expect(validateClaimForm({ ...valid, periodStart: '2026-02-30' }).periodStart).toMatch(
      /valid date/,
    )
    expect(validateClaimForm({ ...valid, periodEnd: '2026-10-31' }).periodEnd).toMatch(
      /on or after/,
    )
    expect(validateClaimForm({ ...valid, periodEnd: '2027-12-01' }).periodEnd).toMatch(
      /366/,
    )
  })

  it('rejects an overlong claim id', () => {
    expect(validateClaimForm({ ...valid, claimId: 'a'.repeat(65) }).claimId).toMatch(/3–64/)
  })
})

describe('validateClaimId', () => {
  it('accepts a normal id', () => {
    expect(validateClaimId('nw-2026-11')).toBeNull()
  })

  it('rejects an empty id', () => {
    expect(validateClaimId('   ')).toMatch(/Enter/)
  })
})
