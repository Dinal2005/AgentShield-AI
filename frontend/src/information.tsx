import fictional from '../../docs/evaluation/fictional_case_outcomes.json'
import { BookOpen, Database, Layers3, ShieldCheck } from 'lucide-react'
import { useCallback } from 'react'
import type { Session } from './api/client'
import { LiveComparison } from './enterprise'
import { SUITE } from './operations'
import { engineName, Heading, Remote, useRemote } from './ui'

export function Policies({ session }: { session: Session }) {
  const load = useCallback((signal: AbortSignal) => session.policies(SUITE, signal), [session])
  const policies = useRemote(load)
  return <>
    <Heading title="Policy comparison" description="See how the static baseline and context-aware engine evaluate tool permissions." />
    <section className="panel">
      <h2>Recorded fictional comparison</h2>
      <p>{fictional.proposal_cases} matched proposals · Static {fictional.outcomes.static.ALLOW} ALLOW / {fictional.outcomes.static.DENY} DENY · Context-aware {fictional.outcomes.contextual.ALLOW} ALLOW / {fictional.outcomes.contextual.DENY} DENY</p>
      <p>Recorded software demonstration results. Live comparison requires auditor privileges.</p>
      <div className="table-scroll" tabIndex={0} role="region" aria-label="Recorded fictional comparison"><table>
        <thead><tr><th scope="col">Scenario</th><th scope="col">Preset</th><th scope="col">Static outcome and reason</th><th scope="col">Context-aware outcome and reason</th></tr></thead>
        <tbody>{fictional.cases.map(row => <tr key={row.scenario + row.preset}>
          <th scope="row">{row.scenario}</th><td>{row.preset}</td>
          <td>{row.engines.static.outcome} · <code>{row.engines.static.reason_code}</code></td>
          <td>{row.engines.contextual.outcome} · <code>{row.engines.contextual.reason_code}</code></td>
        </tr>)}</tbody>
      </table></div>
    </section>
    <LiveComparison session={session} />
    <div className="split">
      <section className="panel"><Layers3 className="accent" aria-hidden="true" /><h2>Static policy</h2>
        <p>Checks exact tool and operation permissions against the configured policy baseline.</p>
        <ul className="list"><li>Tool and operation must match configured permissions.</li><li>Task-specific resource, recipient and destination restrictions are outside the static baseline.</li></ul>
      </section>
      <section className="panel"><ShieldCheck className="accent" aria-hidden="true" /><h2>Context-aware policy</h2>
        <p>Uses the same baseline checks alongside controlled task context.</p>
        <ul className="list"><li>Resolves context through configured providers.</li><li>Checks applicable resource, recipient and destination scope.</li><li>Evaluates explicit conditions against trusted facts.</li></ul>
      </section>
    </div>
    <section className="panel"><h2>Fictional example</h2>
      <p>A document read may satisfy the baseline tool permission. If the task grants access to Doc-A only, the context-aware engine can deny a proposal to read Doc-Z.</p>
      <p>Operational policy selection is controlled by the gateway. Comparative AgentDojo experimental results remain unverified.</p>
    </section>
    <section className="panel"><h2>Live policy metadata</h2><p>First page for the demonstration suite. Requires auditor access.</p>
      <Remote value={policies}>{data => data.items.length ? <ul className="simple-list">{data.items.map(item => <li key={item.policy_version}>
        <strong>{engineName(item.engine)}</strong><span>{item.active ? 'Active' : 'Inactive'} · revision {item.revision}</span><code>{item.policy_version}</code>
      </li>)}</ul> : <p className="notice">No policy metadata was returned.</p>}</Remote>
    </section>
  </>
}

export function System({ connectivity, refresh, local }: { connectivity: string; refresh: () => void; local: boolean }) {
  return <>
    <Heading title="System information" description="Inspect local connectivity and the documented gateway architecture." action={<button className="secondary" onClick={refresh}>Refresh status</button>} />
    <section className="panel"><h2>Runtime verification</h2><dl className="details"><dt>Gateway readiness</dt><dd role="status">{connectivity}</dd><dt>Persistence mode</dt><dd>{local ? 'Memory-backed local assessor session' : 'Unavailable through the public health contract.'}</dd></dl></section>
    <div className="split">
      <section className="panel"><Layers3 className="accent" aria-hidden="true" /><h2>Application architecture</h2><ul className="list">
        <li>React and TypeScript browser client</li><li>FastAPI and Pydantic HTTP boundary</li><li>Static and context-aware authorisation engines</li>
      </ul></section>
      <section className="panel"><Database className="accent" aria-hidden="true" /><h2>Documented persistence</h2><p>The local PostgreSQL 16 profile uses SQLAlchemy and Alembic for transactional decision and audit storage.</p></section>
    </div>
    <section className="panel"><BookOpen className="accent" aria-hidden="true" /><h2>Demonstration scope</h2><p>Published archive analytics, dataset feasibility analysis and local software verification are complete. Comparative AgentDojo experiments remain unverified.</p></section>
  </>
}
