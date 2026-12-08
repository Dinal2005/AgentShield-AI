/** Local transport with an abort scope tied to one in-memory session. */
import { auditEvent, comparison, datasetPage, decision, object, page, policy, scenarios, tool } from './contracts'
import type { Decision, Guard, Preset, Proposal } from './contracts'

export class ApiError extends Error {
  constructor(readonly status: number, message: string, readonly requestId?: string) {
    super(message)
    this.name = 'ApiError'
  }
}
const messages: Record<number, string> = {
  400: 'The request could not be read.',
  401: 'The demonstration credential is invalid or expired.',
  403: 'This credential does not have access to this resource.',
  404: 'This decision is unavailable.',
  413: 'The proposal exceeds the request size limit.',
  415: 'The API rejected the request format.',
  422: 'The API rejected one or more proposal or request fields.',
  500: 'The API encountered an unexpected error.',
  503: 'The authorisation service or required storage is unavailable.',
}

export function apiOrigin(value: string | undefined): string {
  if (!value) return ''
  const parsed = new URL(value)
  if (
    !['http:', 'https:'].includes(parsed.protocol) ||
    !['127.0.0.1', 'localhost', '[::1]'].includes(parsed.hostname) ||
    parsed.username || parsed.password || parsed.pathname !== '/' || parsed.search || parsed.hash
  ) {
    throw new Error('The dashboard requires a loopback API origin.')
  }
  return parsed.origin
}

export function displayError(error: unknown): string {
  if (!(error instanceof ApiError)) return 'The operation could not be completed.'
  return error.requestId ? error.message + ' Request reference ' + error.requestId + '.' : error.message
}
export function cancelled(error: unknown): boolean {
  return error instanceof DOMException && error.name === 'AbortError'
}
type Health = { status: 'ready' | 'unavailable' }
const isHealth: Guard<Health> = (value): value is Health =>
  object(value) && (value.status === 'ready' || value.status === 'unavailable')

async function request<T>(
  path: string, guard: Guard<T>, signal: AbortSignal,
  options: { credential?: string; proposal?: Proposal; readiness?: boolean; local?: boolean } = {},
): Promise<T> {
  const headers = new Headers({ Accept: 'application/json' })
  if (options.local) headers.set('X-AgentShield-Local', '1')
  if (options.credential) headers.set('Authorization', 'Bearer ' + options.credential)
  if (options.proposal) headers.set('Content-Type', 'application/json')
  let response: Response
  const timeout = AbortSignal.timeout(10_000)
  try {
    response = await fetch(apiOrigin(import.meta.env.VITE_API_BASE_URL) + path, {
      signal: AbortSignal.any([signal, timeout]), headers,
      method: options.proposal ? 'POST' : 'GET',
      body: options.proposal ? JSON.stringify(options.proposal) : undefined,
      redirect: 'error', cache: 'no-store', credentials: options.local ? 'same-origin' : 'omit',
    })
  } catch (error) {
    if (cancelled(error)) throw error
    throw new ApiError(0, timeout.aborted ? 'The local API did not respond in time.' : 'The local API could not be reached.')
  }
  let data: unknown = null
  try {
    data = await response.json()
  } catch (error) {
    if (cancelled(error)) throw error
    if (timeout.aborted) throw new ApiError(0, 'The local API did not respond in time.')
  }
  if (!response.ok && !(options.readiness && response.status === 503 && isHealth(data) && data.status === 'unavailable')) {
    const requestId = object(data) && typeof data.request_id === 'string' && /^[a-f0-9]{32}$/.test(data.request_id)
      ? data.request_id
      : undefined
    const message = response.status === 503 && object(data) && data.code === 'DATASET_INDEX_UNAVAILABLE'
      ? 'The local dataset index is unavailable. Generate and configure the index to browse published metadata.'
      : response.status === 503 && object(data) && data.code === 'AUDIT_UNAVAILABLE'
      ? 'The API could not confirm that the decision was journalled.'
      : messages[response.status] ?? 'The API could not complete the request.'
    throw new ApiError(response.status, message, requestId)
  }
  if (!guard(data)) throw new ApiError(0, 'The local API returned an unexpected response.')
  return data
}

export const health = (signal: AbortSignal) => request('/health', isHealth, signal, { readiness: true })

export async function localSession(close = false): Promise<boolean> {
  if (apiOrigin(import.meta.env.VITE_API_BASE_URL)) return false
  const response = await fetch('/api/v1/demo/session' + (close ? '/end' : ''), {
    method: 'POST', headers: { 'X-AgentShield-Local': '1' },
    credentials: 'same-origin', cache: 'no-store', redirect: 'error',
    signal: AbortSignal.timeout(3000),
  })
  if (close) return response.status === 204
  if (!response.ok) return false
  const data: unknown = await response.json()
  return object(data) && data.mode === 'local_demo'
}

export class Session {
  #controller = new AbortController()
  #credential: string

  constructor(credential: string, private readonly expired: (session: Session) => void, readonly local = false) {
    this.#credential = credential
  }
  close(): void {
    this.#credential = ''
    this.#controller.abort()
  }
  async #call<T>(path: string, guard: Guard<T>, signal?: AbortSignal, proposal?: Proposal): Promise<T> {
    const scope = this.#controller.signal
    scope.throwIfAborted()
    try {
      return await request(path, guard, signal ? AbortSignal.any([scope, signal]) : scope, {
        credential: this.#credential, proposal, local: this.local,
      })
    } catch (error) {
      if (error instanceof ApiError && error.status === 401 && !scope.aborted) this.expired(this)
      throw error
    }
  }
  tools(suite: string, signal?: AbortSignal) {
    return this.#call('/api/v1/tools?' + new URLSearchParams({ suite }), page(tool), signal)
  }
  policies(suite: string, signal?: AbortSignal) {
    return this.#call('/api/v1/policies?' + new URLSearchParams({ suite }), page(policy), signal)
  }
  dataset(query: URLSearchParams, signal?: AbortSignal) {
    return this.#call('/api/v1/research/dataset?' + query, datasetPage, signal)
  }
  async scenarios(signal?: AbortSignal) {
    try {
      return await this.#call('/api/v1/demo/scenarios', scenarios, signal)
    } catch (error) {
      if (error instanceof ApiError && error.status === 404) return null
      throw error
    }
  }
  async compare(scenario: string, preset: Preset, signal?: AbortSignal) {
    try {
      return await this.#call('/api/v1/demo/comparison?' + new URLSearchParams({ scenario, preset }), comparison, signal)
    } catch (error) {
      if (error instanceof ApiError && error.status === 404) throw new ApiError(404, 'Live comparison is disabled or this scenario is unavailable.')
      throw error
    }
  }
  authorise(proposal: Proposal, signal?: AbortSignal) {
    return this.#call('/api/v1/authorisations', decision, signal, proposal)
  }
  decision(id: string, signal?: AbortSignal): Promise<Decision> {
    return this.#call('/api/v1/decisions/' + encodeURIComponent(id), decision, signal)
  }
  audit(cursor: string | null, limit: number, signal?: AbortSignal) {
    const query = new URLSearchParams({ limit: String(limit) })
    if (cursor !== null) query.set('cursor', cursor)
    return this.#call('/api/v1/audit-events?' + query, page(auditEvent), signal)
  }
}
