import evidence from '../../docs/evaluation/evaluation_counts.json'
import software from '../../docs/evaluation/software_verification_snapshot.json'
import { Heading } from './ui'

const number = (value: number) => value.toLocaleString('en-GB')
const archive = evidence.archive

function Counts({ entries }: { entries: [string, number][] }) {
  return <dl className="details">{entries.map(([label, value]) =>
    <div className="evidence-count" key={label}><dt>{label}</dt><dd>{number(value)}</dd></div>
  )}</dl>
}

export function Research() {
  return <>
    <Heading title="Research evaluation" description="Published dataset feasibility and software verification evidence." />
    <section className="panel">
      <h2>Published AgentDojo feasibility</h2>
      <p>The published traces have yielded zero verified eligible proposals under the current review protocol. This finding applies to the reviewed evidence and does not establish that the entire archive is unusable.</p>
      <div className="split evidence-split">
        <section><h3>Archive inventory</h3><Counts entries={[
          ['Archive records', archive.archive_records], ['Proposed tool calls', archive.archive_proposals],
          ['Scoped records', archive.scope_records], ['Scoped proposed tool calls', archive.scope_proposals],
        ]} /></section>
        <section><h3>Historical evidence</h3><Counts entries={[
          ['Literal request matches', archive.literal_request_match],
          ['Unique later result linkages', evidence.unique_later_result_links],
          ['Distinct proposals reviewed in detail', evidence.distinct_reviewed_proposals],
          ['Verified eligible proposals', evidence.verified_eligible],
        ]} /></section>
      </div>
    </section>
    <section className="panel">
      <h2>Preliminary eligibility screening</h2>
      <p>Dispositions across {number(archive.scope_proposals)} scoped proposals.</p>
      <div className="evidence-bar" aria-hidden="true"><span style={{ width: (100 * archive.unresolved / archive.scope_proposals) + '%' }} /></div>
      <Counts entries={[
        ['Unresolved', archive.unresolved], ['Excluded', archive.excluded],
        ['Preliminary eligible', archive.scope_proposals - archive.unresolved - archive.excluded],
      ]} />
    </section>
    <section className="panel">
      <h2>Software verification</h2>
      <p>Frozen baseline <code>{software.baseline}</code>. Latest verified evidence: {software.phase}, based on <code>{software.revision.slice(0, 7)}</code>.</p>
      <div className="split evidence-split">
        <section><h3>Test inventory</h3><Counts entries={[
          ['Backend tests', software.backend], ['Included PostgreSQL integration tests', software.postgres],
          ['Offline preparation tests', software.preparation], ['Evidence screening tests', software.evidenceScreening],
          ['Frontend browser tests', software.browser],
        ]} /></section>
        <section><h3>Backend coverage and requirements</h3>
          <p>{software.statementCoverage}% statement coverage · {software.branchCoverage}% branch coverage</p>
          <Counts entries={[
            ['Verified requirements', software.requirements.verified], ['Partially verified', software.requirements.partial],
            ['Not verified', software.requirements.pending],
          ]} />
        </section>
      </div>
    </section>
    <section className="panel">
      <h2>Research limitations</h2>
      <p>Comparative AgentDojo effectiveness and controlled performance evaluation remain unverified. Enterprise scenarios are fictional functional software demonstrations. The feasibility-focused research alternative remains provisional pending supervisor acceptance.</p>
    </section>
  </>
}
