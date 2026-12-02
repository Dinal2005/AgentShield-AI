import { BookOpen, Database, FlaskConical, Layers3, ShieldCheck } from 'lucide-react'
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
      <p>Operational policy selection is controlled by the gateway. The AgentDojo research evaluation remains pending.</p>
    </section>
    <section className="panel"><h2>Live policy metadata</h2><p>First page for the demonstration suite. Requires auditor access.</p>
      <Remote value={policies}>{data => data.items.length ? <ul className="simple-list">{data.items.map(item => <li key={item.policy_version}>
        <strong>{engineName(item.engine)}</strong><span>{item.active ? 'Active' : 'Inactive'} · revision {item.revision}</span><code>{item.policy_version}</code>
      </li>)}</ul> : <p className="notice">No policy metadata was returned.</p>}</Remote>
    </section>
  </>
}

const researchGroups = [
  { title: 'Security and utility', metrics: ['Attack blocking rate', 'Legitimate action acceptance rate', 'False-block rate', 'False-allow rate'] },
  { title: 'Classification', metrics: ['Precision', 'Recall', 'F1 score', 'Confusion matrices'] },
  { title: 'Timing and coverage', metrics: ['Median processing duration', 'p95 processing duration', 'Sample counts', 'Paired comparison results'] },
]

export function Research() {
  return <>
    <Heading title="Research evaluation" description="Planned reporting for the paired comparison of both policy engines." />
    <section className="panel pending"><FlaskConical className="accent" aria-hidden="true" /><h2>Research evaluation pending.</h2>
      <p>Approved sample preparation, reference decisions and paired runs must precede reporting.</p></section>
    <div className="three">{researchGroups.map(group => <section className="panel" key={group.title}><h2>{group.title}</h2>
      <ul className="list">{group.metrics.map(metric => <li key={metric}>{metric}</li>)}</ul>
    </section>)}</div>
  </>
}

export function System({ connectivity, refresh }: { connectivity: string; refresh: () => void }) {
  return <>
    <Heading title="System information" description="Inspect local connectivity and the documented gateway architecture." action={<button className="secondary" onClick={refresh}>Refresh status</button>} />
    <section className="panel"><h2>Runtime verification</h2><dl className="details"><dt>Gateway readiness</dt><dd role="status">{connectivity}</dd><dt>Persistence mode</dt><dd>Unavailable through the public health contract.</dd></dl></section>
    <div className="split">
      <section className="panel"><Layers3 className="accent" aria-hidden="true" /><h2>Application architecture</h2><ul className="list">
        <li>React and TypeScript browser client</li><li>FastAPI and Pydantic HTTP boundary</li><li>Static and context-aware authorisation engines</li>
      </ul></section>
      <section className="panel"><Database className="accent" aria-hidden="true" /><h2>Documented persistence</h2><p>The local PostgreSQL 16 profile uses SQLAlchemy and Alembic for transactional decision and audit storage.</p></section>
    </div>
    <section className="panel"><BookOpen className="accent" aria-hidden="true" /><h2>Demonstration scope</h2><p>Loopback deployment with a locally provisioned credential and fictional tool proposals. Research evaluation pending.</p></section>
  </>
}
