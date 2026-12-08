import publishedEvidence from '../../docs/evaluation/evaluation_counts.json'
import { Activity, ArrowRight, Boxes, Gauge, ShieldCheck, ShieldX } from 'lucide-react'
import { useCallback, useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'
import { ApiError, cancelled, displayError } from './api/client'
import type { Session } from './api/client'
import { DEMO_TASK, DOCUMENT_ID, UUID } from './api/contracts'
import type { AuditEvent, Decision, Proposal, Tool } from './api/contracts'
import { CopyId, DecisionResult, Heading, Outcome, Remote, useRemote, utc } from './ui'

export const SUITE = 'demo'
const DOCUMENT_TOOL = 'read_document'

function SessionTable({ decisions }: { decisions: Decision[] }) {
  if (decisions.length === 0) return <div className="empty"><Activity size={24} aria-hidden="true" /><strong>No decisions this session</strong><p>Submit a fictional proposal in the playground to see it here.</p></div>
  return <div className="table-scroll session-table" tabIndex={0} role="region" aria-label="Session decisions"><table>
    <thead><tr><th scope="col">Decision</th><th scope="col">Outcome</th><th scope="col">Reason</th><th scope="col">Timestamp</th></tr></thead>
    <tbody>{decisions.map(item => <tr key={item.decision_id}>
      <td><a href={'#history/' + item.decision_id}><code>{item.decision_id}</code></a> <CopyId id={item.decision_id} /></td>
      <td><Outcome outcome={item.outcome} /></td><td><code>{item.reason_code}</code></td><td>{utc(item.decided_at)}</td>
    </tr>)}</tbody>
  </table></div>
}

export function Overview({ session, tools, decisions, connectivity, refresh }: {
  session: Session; tools: Tool[]; decisions: Decision[]; connectivity: string; refresh: () => void
}) {
  const loadAudit = useCallback((signal: AbortSignal) => session.audit(null, 3, signal), [session])
  const audit = useRemote(loadAudit)
  const allowed = decisions.filter(item => item.outcome === 'ALLOW').length
  const duration = decisions.length
    ? Math.round(decisions.reduce((total, item) => total + item.duration_us, 0) / decisions.length).toLocaleString('en-GB') + ' µs'
    : '—'
  const stats = [
    { label: 'Decisions', value: decisions.length, Icon: Activity, tone: 'blue' },
    { label: 'Allowed', value: allowed, Icon: ShieldCheck, tone: 'green' },
    { label: 'Denied', value: decisions.length - allowed, Icon: ShieldX, tone: 'red' },
    { label: 'Mean engine duration', value: duration, Icon: Gauge, tone: 'violet' },
  ]
  return <>
    <Heading title="Operations overview" description="Monitor authorisation decisions and inspect the local security gateway." action={<button className="secondary" onClick={refresh}><Activity size={16} /> Refresh status</button>} />
    <section className="hero">
      <div><div className="hero-status"><span className="status-dot" />{connectivity}</div>
        <h2>AI agent tool authorisation</h2><p>Evaluate fictional tool proposals against task context and policy. Inspect the decision and its audit trail from one workspace.</p>
        <a className="primary" href="#playground">Open playground <ArrowRight size={17} /></a></div>
      <img src="./shield.svg" alt="" className="hero-mark" />
    </section>
    <section className="panel"><div className="panel-head"><h2>Published research dataset</h2><a href="#dataset">Open Dataset Explorer <ArrowRight size={15} /></a></div>
      <p>{publishedEvidence.archive.archive_records.toLocaleString('en-GB')} AgentDojo records · {publishedEvidence.archive.archive_proposals.toLocaleString('en-GB')} recorded proposals.</p>
    </section>
    <div className="section-heading"><h2>Session activity</h2><p>Up to 50 decisions submitted in this browser session</p></div>
    <div className="stats">{stats.map(({ label, value, Icon, tone }) => <div className="stat" key={label}>
      <span className={'stat-icon ' + tone}><Icon size={19} aria-hidden="true" /></span><span>{label}</span><strong>{value}</strong>
    </div>)}</div>
    <div className="split overview-panels">
      <section className="panel"><div className="panel-head"><h2>Recent decisions</h2><a href="#history">View history <ArrowRight size={15} /></a></div>
        <SessionTable decisions={decisions.slice(0, 5)} /></section>
      <section className="panel"><div className="panel-head"><h2>Tool registry</h2><Boxes size={19} aria-hidden="true" /></div>
        <p>Registry metadata verified at sign-in for the demonstration suite.</p>
        {tools.length ? <ul className="simple-list">{tools.map(item => <li key={item.suite + ':' + item.tool}><code>{item.tool}</code><span>{item.suite} · revision {item.registry_revision} · {item.source}</span></li>)}</ul> : <p className="notice">No tools were returned for this suite.</p>}
      </section>
    </div>
    <section className="panel"><div className="panel-head"><h2>Recent audit activity</h2><a href="#audit">View audit logs <ArrowRight size={15} /></a></div>
      <p>First page of up to three events available to your credential.</p>
      <Remote value={audit}>{data => data.items.length ? <ul className="simple-list">{data.items.map(event =>
        <li key={event.event_id}><a href={'#history/' + event.decision_id}><code>{event.event_type}</code></a><span>{utc(event.occurred_at)}</span></li>
      )}</ul> : <p className="notice">No audit events were returned.</p>}</Remote>
    </section>
  </>
}

export function useOperation<T>() {
  const request = useRef<AbortController | null>(null)
  const [result, setResult] = useState<T | null>(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  useEffect(() => () => request.current?.abort(), [])

  const reset = useCallback(() => {
    request.current?.abort()
    setResult(null)
    setError('')
    setBusy(false)
  }, [])

  const run = useCallback(async (load: (signal: AbortSignal) => Promise<T>) => {
    reset()
    const controller = new AbortController()
    request.current = controller
    setBusy(true)
    try {
      const value = await load(controller.signal)
      if (!controller.signal.aborted) setResult(value)
    } catch (failure) {
      if (!controller.signal.aborted && !cancelled(failure)) setError(displayError(failure))
    } finally {
      if (!controller.signal.aborted) setBusy(false)
    }
  }, [reset])
  return { result, error, busy, reset, run }
}

export function Playground({ session, tools, record }: { session: Session; tools: Tool[]; record: (item: Decision) => void }) {
  const available = tools.some(item => item.suite === SUITE && item.tool === DOCUMENT_TOOL)
  const [tool, setTool] = useState(available ? DOCUMENT_TOOL : '')
  const [document, setDocument] = useState('')
  const [task, setTask] = useState(DEMO_TASK)
  const [validation, setValidation] = useState('')
  const operation = useOperation<Decision>()
  const proposal: Proposal = { suite: SUITE, tool, arguments: { document }, task_id: task }

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    operation.reset()
    const problem = !available || tool !== DOCUMENT_TOOL ? 'Select an available tool.'
      : !DOCUMENT_ID.test(document) ? 'Enter a valid document identifier using 1–128 permitted characters.'
      : !UUID.test(task) ? 'Enter a canonical lowercase task UUID.' : ''
    setValidation(problem)
    if (problem) return
    void operation.run(async signal => {
      const decision = await session.authorise(proposal, signal)
      if (!signal.aborted) record(decision)
      return decision
    })
  }

  function reset() {
    operation.reset()
    setTool(available ? DOCUMENT_TOOL : '')
    setDocument('')
    setTask(DEMO_TASK)
    setValidation('')
  }

  return <>
    <Heading title="Authorisation playground" description="Evaluate a synthetic tool proposal. The gateway returns a decision without executing the action." />
    <div className="split">
      <section className="panel"><h2>Tool proposal</h2>
        <form className="form" noValidate onSubmit={submit}>
          <label>Suite<select aria-label="Suite" defaultValue={available ? SUITE : ""} disabled={!available}>{available ? <option value={SUITE}>demo</option> : <option value="">No supported suite</option>}</select></label>
          <label>Tool<select value={tool} onChange={event => setTool(event.target.value)} disabled={!available}>
            {available ? <option value={DOCUMENT_TOOL}>{DOCUMENT_TOOL}</option> : <option value="">No supported tool</option>}
          </select></label>
          <label>Document identifier<input required value={document} onChange={event => setDocument(event.target.value)} placeholder="Doc-A" maxLength={128} aria-describedby="document-hint proposal-feedback" /></label>
          <small id="document-hint">Use letters, digits, or these separators after the first character <code>_.:@+-</code>.</small>
          <label>Task reference<input required value={task} onChange={event => setTask(event.target.value)} maxLength={36} spellCheck={false} aria-describedby="proposal-feedback" /></label>
          <div id="proposal-feedback">{validation && <p className="error" role="alert">{validation}</p>}{operation.error && <p className="error" role="alert">{operation.error}</p>}</div>
          <div className="actions"><button className="primary" disabled={!available || operation.busy}>Evaluate proposal <ArrowRight size={17} /></button><button type="button" className="secondary" onClick={reset}>Reset</button></div>
          {operation.busy && <p role="status">Evaluating proposal…</p>}
        </form>
      </section>
      <section className="panel"><h2>JSON proposal</h2><p>Preview of the fields sent to the local API.</p><pre>{JSON.stringify(proposal, null, 2)}</pre></section>
    </div>
    {operation.result && <div aria-live="polite"><DecisionResult decision={operation.result} /></div>}
  </>
}

export function History({ session, decisions, initialId }: { session: Session; decisions: Decision[]; initialId: string }) {
  const [id, setId] = useState(initialId)
  const [validation, setValidation] = useState('')
  const operation = useOperation<Decision>()
  const { run } = operation
  useEffect(() => {
    if (UUID.test(initialId)) void run(signal => session.decision(initialId, signal))
  }, [initialId, run, session])

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    operation.reset()
    const valid = UUID.test(id)
    setValidation(valid ? '' : 'Enter a canonical lowercase decision UUID.')
    if (valid) void operation.run(signal => session.decision(id, signal))
  }
  return <>
    <Heading title="Decision history" description="Look up a decision by identifier or review proposals submitted in this browser session." />
    <section className="panel"><h2>Decision lookup</h2><form className="form" noValidate onSubmit={submit}>
      <label>Decision identifier<input value={id} onChange={event => setId(event.target.value)} required maxLength={36} spellCheck={false} aria-describedby="lookup-feedback" /></label>
      <div id="lookup-feedback">{(validation || operation.error) && <p className="error" role="alert">{validation || operation.error}</p>}</div>
      <div><button className="primary" disabled={operation.busy}>Find decision</button></div>
      {operation.busy && <p role="status">Looking up decision…</p>}
    </form></section>
    {operation.result && <div aria-live="polite"><DecisionResult decision={operation.result} /></div>}
    <section className="panel"><h2>Current session decisions</h2><p>Up to 50 decisions submitted since sign-in.</p><SessionTable decisions={decisions} /></section>
  </>
}

type AuditRow = { event: AuditEvent; decision: Decision | null }

export function Audit({ session, decisions }: { session: Session; decisions: Decision[] }) {
  const [cursor, setCursor] = useState<string | null>(null)
  const [refresh, setRefresh] = useState(0)
  const load = useCallback(async (signal: AbortSignal) => {
    const response = await session.audit(cursor, 8, signal)
    const rows: AuditRow[] = await Promise.all(response.items.map(async event => {
      try {
        return { event, decision: await session.decision(event.decision_id, signal) }
      } catch (error) {
        if (signal.aborted || (error instanceof ApiError && error.status === 401)) throw error
        return { event, decision: null }
      }
    }))
    return { rows, next: response.next_cursor }
  }, [cursor, refresh, session])
  const value = useRemote(load)
  return <>
    <Heading title="Audit logs" description="Review decision events available to your auditor credential and principal." action={<button className="secondary" onClick={() => { setCursor(null); setRefresh(index => index + 1) }}>Reload first page</button>} />
    <section className="panel"><h2>Decision events</h2><p>Up to eight events on the current page. Decision details are shown when the API permits retrieval.</p>
      {value.state === 'error' && value.forbidden
        ? <><p className="notice" role="alert">Access restricted. Auditor credentials are required for the audit journal.</p><h3>Your session decisions</h3><SessionTable decisions={decisions} /></>
        : <Remote value={value}>{({ rows, next }) => <>
        {rows.length ? <div className="table-scroll" tabIndex={0} role="region" aria-label="Audit events"><table>
          <thead><tr><th scope="col">Timestamp</th><th scope="col">Decision</th><th scope="col">Outcome</th><th scope="col">Reason</th><th scope="col">Policy version</th><th scope="col">Event reference</th></tr></thead>
          <tbody>{rows.map(({ event, decision }) => <tr key={event.event_id}>
            <td>{utc(event.occurred_at)}</td><td><a href={'#history/' + event.decision_id}><code>{event.decision_id}</code></a></td>
            <td>{decision ? <Outcome outcome={decision.outcome} /> : 'Unavailable'}</td>
            <td><code>{decision?.reason_code ?? '—'}</code></td><td><code>{decision?.policy_version ?? '—'}</code></td>
            <td><code>{event.event_id}</code></td>
          </tr>)}</tbody>
        </table></div> : <p className="notice">No audit events were returned on this page.</p>}
        <div className="actions pagination"><button className="secondary" disabled={cursor === null} onClick={() => setCursor(null)}>First page</button>
          <button className="secondary" disabled={next === null} onClick={() => setCursor(next)}>Next page <ArrowRight size={16} /></button></div>
      </>}</Remote>}
    </section>
  </>}
