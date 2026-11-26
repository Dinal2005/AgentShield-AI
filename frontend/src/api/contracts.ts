/** Runtime projections of the local FastAPI OpenAPI schemas. */

export type Decision = {
  decision_id: string
  outcome: 'ALLOW' | 'DENY'
  engine: 'STATIC' | 'CONTEXT_AWARE'
  policy_version: string
  reason_code: string
  explanation: string
  rule_id: string | null
  context_id: string | null
  decided_at: string
  duration_us: number
}
export type Tool = { tool: string; suite: string; registry_revision: number; source: 'synthetic' }
export type Policy = {
  policy_id: string
  suite: string
  engine: Decision['engine']
  policy_version: string
  revision: number
  active: boolean
  configuration_digest: string
}
export type AuditEvent = {
  event_id: string
  decision_id: string
  actor_id: string
  event_type: 'DECISION_RECORDED'
  occurred_at: string
}
export type Page<T> = { items: T[]; next_cursor: string | null }
export type Proposal = {
  suite: string
  tool: string
  arguments: { document: string }
  task_id: string
}

export const UUID = /^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/
export const DOCUMENT_ID = /^[A-Za-z0-9][A-Za-z0-9_.:@+-]{0,127}$/
export const DEMO_TASK = '00000000-0000-0000-0000-000000000011'
export type Guard<T> = (value: unknown) => value is T
export const object = (value: unknown): value is Record<string, unknown> =>
  typeof value === 'object' && value !== null && !Array.isArray(value)

const uuid = (value: unknown): value is string => typeof value === 'string' && UUID.test(value)
const nullableUuid = (value: unknown) => value === null || uuid(value)
const timestamp = (value: unknown) => typeof value === 'string' && Number.isFinite(Date.parse(value))
const natural = (value: unknown): value is number =>
  typeof value === 'number' && Number.isSafeInteger(value) && value >= 0
const engine = (value: unknown) => value === 'STATIC' || value === 'CONTEXT_AWARE'

export const decision: Guard<Decision> = (value): value is Decision =>
  object(value) && uuid(value.decision_id) &&
  (value.outcome === 'ALLOW' || value.outcome === 'DENY') && engine(value.engine) &&
  uuid(value.policy_version) && typeof value.reason_code === 'string' &&
  typeof value.explanation === 'string' && nullableUuid(value.rule_id) &&
  nullableUuid(value.context_id) && timestamp(value.decided_at) && natural(value.duration_us) &&
  (value.outcome === 'ALLOW') === (value.reason_code === 'ALLOWED_BY_POLICY')

export const tool: Guard<Tool> = (value): value is Tool =>
  object(value) && typeof value.tool === 'string' && typeof value.suite === 'string' &&
  natural(value.registry_revision) && value.source === 'synthetic'

export const policy: Guard<Policy> = (value): value is Policy =>
  object(value) && uuid(value.policy_id) && typeof value.suite === 'string' &&
  engine(value.engine) && uuid(value.policy_version) && natural(value.revision) &&
  typeof value.active === 'boolean' && typeof value.configuration_digest === 'string' &&
  /^[0-9a-f]{64}$/.test(value.configuration_digest)

export const auditEvent: Guard<AuditEvent> = (value): value is AuditEvent =>
  object(value) && uuid(value.event_id) && uuid(value.decision_id) && uuid(value.actor_id) &&
  value.event_type === 'DECISION_RECORDED' && timestamp(value.occurred_at)

export const page = <T>(item: Guard<T>): Guard<Page<T>> => (value): value is Page<T> =>
  object(value) && Array.isArray(value.items) && value.items.every(item) &&
  (typeof value.next_cursor === 'string' || value.next_cursor === null)
