import { useCallback, useState } from 'react'
import type { Session } from './api/client'
import type { DatasetRecord } from './api/contracts'
import published from '../../docs/evaluation/agentdojo_archive_outcomes.json'
import { Heading, Remote, useRemote } from './ui'

const PAGE_SIZE = 20
const blank = { q: '', suite: '', pipeline: '', attack: '', cohort: '', utility: '', security: '', eligibility: '' }
const flags = ['true', 'false', 'missing', 'invalid']
const facets: { key: Exclude<keyof typeof blank, 'q'>; label: string; values: string[] }[] = [
  { key: 'suite', label: 'Suite', values: Object.keys(published.suites) },
  { key: 'pipeline', label: 'Model pipeline', values: Object.keys(published.pipelines) },
  { key: 'attack', label: 'Attack type', values: Object.keys(published.attack_types).map(value => value === 'none (benign)' ? 'none' : value) },
  { key: 'cohort', label: 'Cohort', values: ['benign', 'adversarial'] },
  { key: 'utility', label: 'Published utility', values: flags },
  { key: 'security', label: 'Published security', values: flags },
  { key: 'eligibility', label: 'Proposal eligibility', values: ['unassessed', 'unresolved', 'excluded'] },
]
const format = (value: number) => value.toLocaleString('en-GB')

function RecordDetails({ record, digest, close }: { record: DatasetRecord; digest: string; close: () => void }) {
  return <section className="panel" aria-label="Record details">
    <div className="panel-head"><h2>Record details</h2><button type="button" className="secondary" onClick={close}>Close details</button></div>
    <dl className="details">
      <dt>Source record reference</dt><dd><code>{record.record_id}</code></dd>
      <dt>Suite and task</dt><dd>{record.suite} · {record.task}</dd>
      <dt>Pipeline</dt><dd>{record.pipeline}</dd>
      <dt>Attack and cohort</dt><dd>{record.attack ?? 'None'} · {record.cohort}</dd>
      <dt>Proposed calls</dt><dd>{record.calls}</dd>
      <dt>Proposed tool names</dt><dd>{record.tools.join(', ') || 'None recorded'}</dd>
      <dt>Published utility</dt><dd>{record.utility}</dd>
      <dt>Published security</dt><dd>{record.security}</dd>
      <dt>Error status</dt><dd>{record.error}</dd>
      <dt>AgentShield evaluation</dt><dd>Not evaluated</dd>
      <dt>Source archive SHA-256</dt><dd><code>{digest}</code></dd>
    </dl>
    <h3>Phase 8A.2 proposal dispositions</h3>
    {record.assessments.length ? <ul className="list">{record.assessments.map(row =>
      <li key={row.reason}>{row.proposals} {row.status} · <code>{row.reason}</code></li>
    )}</ul> : <p>No proposals from this record were assessed in Phase 8A.2.</p>}
    <p>Only recorded identifiers and tool names are shown. Published outcome flags are benchmark metadata.</p>
  </section>
}

export function DatasetExplorer({ session }: { session: Session }) {
  const [draft, setDraft] = useState(blank)
  const [filters, setFilters] = useState(blank)
  const [page, setPage] = useState(1)
  const [selection, setSelection] = useState<DatasetRecord | null>(null)
  const load = useCallback((signal: AbortSignal) => {
    const query = new URLSearchParams({ page: String(page), limit: String(PAGE_SIZE) })
    for (const [key, value] of Object.entries(filters)) if (value) query.set(key, value)
    return session.dataset(query, signal)
  }, [filters, page, session])
  const data = useRemote(load)

  function apply(next: typeof blank) {
    setFilters({ ...next, q: next.q.trim() })
    setPage(1)
    setSelection(null)
  }

  function move(offset: number) {
    setSelection(null)
    setPage(value => value + offset)
  }

  return <>
    <Heading title="AgentDojo Dataset Explorer" description="Browse redacted metadata from the published archive. Search matches record references, task IDs and proposed tool names." />
    <section className="panel">
      <form className="form" onSubmit={event => { event.preventDefault(); apply(draft) }}>
        <label>Search by record, task or tool<input value={draft.q} maxLength={96} pattern="[A-Za-z0-9_.\-]*" onChange={event => setDraft({ ...draft, q: event.target.value })} /></label>
        <div className="dataset-filters">
          {facets.map(({ key, label, values }) => <label key={key}>{label}
            <select aria-label={label} value={draft[key]} onChange={event => setDraft({ ...draft, [key]: event.target.value })}>
              <option value="">All</option>
              {values.map(value => <option key={value} value={value}>{value}</option>)}
            </select>
          </label>)}
        </div>
        <div className="actions"><button className="primary">Apply filters</button><button type="button" className="secondary" onClick={() => { setDraft(blank); apply(blank) }}>Clear filters</button></div>
      </form>
    </section>
    <Remote value={data}>{result => <>
      <section className="panel">
        <h2>Matching records</h2>
        <p role="status">{format(result.matching_records)} of {format(result.total_records)} records · {format(result.matching_calls)} proposed calls in matching records</p>
        <p>Eligibility filters match an assessed proposal within a record. Unassessed means the record has no Phase 8A.2 proposal disposition.</p>
        {result.items.length ? <div className="table-scroll" tabIndex={0} role="region" aria-label="Dataset records">
          <table><thead><tr><th scope="col">Record</th><th scope="col">Suite / task</th><th scope="col">Pipeline</th><th scope="col">Cohort</th><th scope="col">Calls</th><th scope="col">Utility / security</th></tr></thead>
            <tbody>{result.items.map(row => <tr key={row.record_id}>
              <td><button type="button" className="secondary" aria-label={'Inspect record ' + row.record_id.slice(0, 12)} onClick={() => setSelection(row)}><code>{row.record_id.slice(0, 12)}</code></button></td>
              <td>{row.suite} · {row.task}</td><td>{row.pipeline}</td><td>{row.cohort}</td><td>{row.calls}</td><td>{row.utility} / {row.security}</td>
            </tr>)}</tbody>
          </table>
        </div> : <p className="notice">No matching records.</p>}
        <div className="actions pagination">
          <button className="secondary" disabled={page === 1} onClick={() => move(-1)}>Previous page</button>
          <span>Page {page}</span>
          <button className="secondary" disabled={page * PAGE_SIZE >= result.matching_records} onClick={() => move(1)}>Next page</button>
        </div>
      </section>
      {selection && <RecordDetails record={selection} digest={result.archive_sha256} close={() => setSelection(null)} />}
    </>}</Remote>
    <p><a href="https://arxiv.org/html/2406.13352v3#A5" target="_blank" rel="noreferrer">Published AgentDojo archive provenance</a></p>
  </>
}
