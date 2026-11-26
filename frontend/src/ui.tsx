import { Check, Clipboard, ShieldCheck, ShieldX } from 'lucide-react'
import { useEffect, useState } from 'react'
import type { ReactNode } from 'react'
import { ApiError, cancelled, displayError } from './api/client'
import type { Decision } from './api/contracts'

export const utc = (time: string) => new Date(time).toISOString().replace('T', ' ').replace('Z', ' UTC')
export const engineName = (engine: Decision['engine']) => engine === 'STATIC' ? 'Static' : 'Context-aware'

type Load<T> = { state: 'loading' } | { state: 'ready'; data: T } | { state: 'error'; message: string; forbidden: boolean }

export function useRemote<T>(load: (signal: AbortSignal) => Promise<T>): Load<T> {
  const [value, setValue] = useState<Load<T>>({ state: 'loading' })
  useEffect(() => {
    const controller = new AbortController()
    setValue({ state: 'loading' })
    void load(controller.signal).then(data => {
      if (!controller.signal.aborted) setValue({ state: 'ready', data })
    }).catch((error: unknown) => {
      if (!controller.signal.aborted && !cancelled(error)) {
        setValue({ state: 'error', message: displayError(error), forbidden: error instanceof ApiError && error.status === 403 })
      }
    })
    return () => controller.abort()
  }, [load])
  return value
}

export function Remote<T>({ value, children }: { value: Load<T>; children: (data: T) => ReactNode }) {
  if (value.state === 'loading') return <p className="notice" role="status">Loading from the local API…</p>
  if (value.state === 'error') return <p className="notice" role="alert">{value.forbidden ? 'Access restricted. ' : ''}{value.message}</p>
  return children(value.data)
}

export function Heading({ title, description, action }: { title: string; description: string; action?: ReactNode }) {
  return <div className="page-heading"><div><h1>{title}</h1><p>{description}</p></div>{action}</div>
}

export function Outcome({ outcome }: { outcome: Decision['outcome'] }) {
  const Icon = outcome === 'ALLOW' ? ShieldCheck : ShieldX
  return <span className={'badge ' + outcome.toLowerCase()}><Icon size={15} aria-hidden="true" />{outcome}</span>
}

export function CopyId({ id }: { id: string }) {
  const [message, setMessage] = useState('')
  async function copy() {
    try {
      await navigator.clipboard.writeText(id)
      setMessage('Copied')
    } catch {
      setMessage('Copy unavailable')
    }
  }
  return <span className="copy">
    <button type="button" className="icon-button" aria-label="Copy decision identifier" onClick={() => void copy()}>
      {message === 'Copied' ? <Check size={16} /> : <Clipboard size={16} />}
    </button>
    <span role="status">{message}</span>
  </span>
}

export function DecisionResult({ decision }: { decision: Decision }) {
  return <section className="panel decision-result" aria-label="Authorisation decision">
    <div className="panel-head"><h2>Decision result</h2><Outcome outcome={decision.outcome} /></div>
    <p>{decision.explanation}</p>
    <dl className="details">
      <dt>Reason code</dt><dd><code>{decision.reason_code}</code></dd>
      <dt>Decision ID</dt><dd><code>{decision.decision_id}</code> <CopyId key={decision.decision_id} id={decision.decision_id} /></dd>
      <dt>Engine</dt><dd>{engineName(decision.engine)} <code>{decision.engine}</code></dd>
      <dt>Policy version</dt><dd><code>{decision.policy_version}</code></dd>
      <dt>Decided at</dt><dd>{utc(decision.decided_at)}</dd>
      <dt>Processing duration</dt><dd>{decision.duration_us.toLocaleString('en-GB')} µs <span className="muted">engine evaluation</span></dd>
      {decision.rule_id && <><dt>Rule reference</dt><dd><code>{decision.rule_id}</code></dd></>}
      {decision.context_id && <><dt>Context reference</dt><dd><code>{decision.context_id}</code></dd></>}
    </dl>
  </section>
}
