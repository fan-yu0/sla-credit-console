export interface ClaimForm {
  claimId: string
  vendor: string
  statusUrl: string
  requiredUptimeBps: string
  periodStart: string
  periodEnd: string
}

export interface CreditClaim {
  publisher: string
  claimId: string
  vendor: string
  statusUrl: string
  requiredUptimeBps: number
  periodStart: string
  periodEnd: string
  periodDays: number
  state: number
  decision: number
  uptimeBps: number
  creditBps: number
  downtimeMinutes: number
  totalMinutes: number
  consistency: string
  coverageStart: string
  coverageEnd: string
  coverageStatus: number
  summary: string
  round: number
}

export type TransactionPhase =
  | 'idle'
  | 'preparing'
  | 'signing'
  | 'submitted'
  | 'finalized'
  | 'error'

export interface TransactionState {
  phase: TransactionPhase
  action?: 'register' | 'assess'
  hash?: string
  message?: string
}

export interface Notice {
  tone: 'success' | 'error' | 'info'
  message: string
}
