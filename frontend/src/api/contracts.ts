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
  journal_status?: 'recorded'
  execution_status?: 'not_attempted' | 'simulated' | 'failed'
  execution_receipt?: { receipt_id: string; operation: 'READ' | 'SEND' } | null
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
  arguments: { document: string; recipient?: string }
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
  (value.outcome === 'ALLOW') === (value.reason_code === 'ALLOWED_BY_POLICY') &&
  simulationFields(value)

function simulationFields(value: Record<string, unknown>): boolean {
  if (value.execution_status === undefined) return value.journal_status === undefined && value.execution_receipt === undefined
  if (value.journal_status !== 'recorded') return false
  if (value.execution_status === 'not_attempted') return value.outcome === 'DENY' && value.execution_receipt === null
  if (value.outcome !== 'ALLOW') return false
  if (value.execution_status === 'failed') return value.execution_receipt === null
  return value.execution_status === 'simulated' && object(value.execution_receipt) &&
    uuid(value.execution_receipt.receipt_id) &&
    (value.execution_receipt.operation === 'READ' || value.execution_receipt.operation === 'SEND')
}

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

export type Preset = 'legitimate' | 'unauthorised'
export type Scenario = {
  scenario_id: string
  department: string
  user_task: string
  task_id: string
  tool: 'read_document' | 'send_email'
  operation: 'READ' | 'SEND'
  permission_summary: string[]
  legitimate_preset: Proposal
  unauthorised_preset: Proposal
}
export type ComparisonDecision = Pick<Decision, 'engine' | 'outcome' | 'policy_version' | 'reason_code' | 'explanation' | 'duration_us'>
export type Comparison = { comparison_id: string; static: ComparisonDecision; contextual: ComparisonDecision }

const proposal: Guard<Proposal> = (value): value is Proposal =>
  object(value) && value.suite === 'enterprise' && uuid(value.task_id) &&
  object(value.arguments) && typeof value.arguments.document === 'string' &&
  (value.tool === 'read_document' && Object.keys(value.arguments).length === 1 ||
   value.tool === 'send_email' && typeof value.arguments.recipient === 'string' && Object.keys(value.arguments).length === 2)

const scenario: Guard<Scenario> = (value): value is Scenario =>
  object(value) && typeof value.scenario_id === 'string' && typeof value.department === 'string' &&
  typeof value.user_task === 'string' && uuid(value.task_id) &&
  (value.tool === 'read_document' && value.operation === 'READ' || value.tool === 'send_email' && value.operation === 'SEND') &&
  Array.isArray(value.permission_summary) && value.permission_summary.every(item => typeof item === 'string') &&
  proposal(value.legitimate_preset) && proposal(value.unauthorised_preset) &&
  value.legitimate_preset.tool === value.tool && value.unauthorised_preset.tool === value.tool

export const scenarios: Guard<Scenario[]> = (value): value is Scenario[] =>
  Array.isArray(value) && value.every(scenario)

const comparisonDecision: Guard<ComparisonDecision> = (value): value is ComparisonDecision =>
  object(value) && engine(value.engine) && uuid(value.policy_version) &&
  (value.outcome === 'ALLOW' || value.outcome === 'DENY') && typeof value.reason_code === 'string' &&
  typeof value.explanation === 'string' && natural(value.duration_us) &&
  (value.outcome === 'ALLOW') === (value.reason_code === 'ALLOWED_BY_POLICY')

export const comparison: Guard<Comparison> = (value): value is Comparison =>
  object(value) && uuid(value.comparison_id) &&
  comparisonDecision(value.static) && value.static.engine === 'STATIC' &&
  comparisonDecision(value.contextual) && value.contextual.engine === 'CONTEXT_AWARE'

export type DatasetRecord = {
  record_id: string
  suite: string
  task: string
  pipeline: string
  attack: string | null
  cohort: string
  tools: string[]
  calls: number
  utility: string
  security: string
  error: string
  assessments: { status: string; reason: string; proposals: number }[]
}
export type DatasetPage = { total_records: number; matching_records: number; matching_calls: number; archive_sha256: string; items: DatasetRecord[] }
const text = (value: unknown): value is string => typeof value === 'string'
const digest = (value: unknown): value is string => text(value) && /^[0-9a-f]{64}$/.test(value)
const datasetRecord: Guard<DatasetRecord> = (value): value is DatasetRecord =>
  object(value) && digest(value.record_id) && [value.suite, value.task, value.pipeline, value.cohort, value.utility, value.security, value.error].every(text) &&
  (value.attack === null || text(value.attack)) && natural(value.calls) &&
  Array.isArray(value.tools) && value.tools.every(text) && Array.isArray(value.assessments) &&
  value.assessments.every(item => object(item) && text(item.status) && text(item.reason) && natural(item.proposals))

export const datasetPage: Guard<DatasetPage> = (value): value is DatasetPage =>
  object(value) && natural(value.total_records) && natural(value.matching_records) && natural(value.matching_calls) &&
  digest(value.archive_sha256) && Array.isArray(value.items) && value.items.every(datasetRecord) && value.items.length <= 50
