import evidence from '../../docs/evaluation/evaluation_counts.json'
import published from '../../docs/evaluation/agentdojo_archive_outcomes.json'
import fictional from '../../docs/evaluation/fictional_outcomes.json'
import software from '../../docs/evaluation/software_verification_snapshot.json'
import { Heading } from './ui'

const number = (value: number) => value.toLocaleString('en-GB')
const archive = evidence.archive

function Counts({ entries }: { entries: [string, number][] }) {
  return <dl className="details">{entries.map(([label, value]) =>
    <div className="evidence-count" key={label}><dt>{label}</dt><dd>{number(value)}</dd></div>
  )}</dl>
}

type Tally = Record<string, number>
const cohorts: [string, Tally][] = [['Benign', published.cohorts.benign], ['Adversarial', published.cohorts.adversarial]]
const count = (values: Tally, field: string) => values[field] ?? 0
const total = (values: Tally, field: string) => count(values, field + '_true') + count(values, field + '_false')
const distribution = (values: Record<string, number>): [string, number][] =>
  Object.entries(values).sort(([a, left], [b, right]) => right - left || a.localeCompare(b))

function DistributionChart({ title, denominator, entries }: {
  title: string; denominator: number; entries: [string, number][]
}) {
  return <figure className="distribution">
    <figcaption>{title} · n = {number(denominator)}</figcaption>
    <ul>{entries.map(([label, amount]) => <li key={label}>
      <span>{label}</span><strong>{number(amount)}</strong>
      <div className="distribution-track" aria-hidden="true"><span style={{ width: (100 * amount / denominator) + '%' }} /></div>
    </li>)}</ul>
  </figure>
}

function OutcomeTable() {
  return <div className="table-scroll" tabIndex={0} role="region" aria-label="Recorded benchmark outcomes">
    <table><caption>Published record-level Boolean outcomes</caption><thead><tr>
      <th scope="col">Cohort and field</th><th scope="col">True</th><th scope="col">False</th>
      <th scope="col">Valid</th><th scope="col">True / valid</th><th scope="col">Missing</th><th scope="col">Invalid</th>
    </tr></thead><tbody>
      {cohorts.flatMap(([name, values]) => ['utility', 'security'].map(field => <tr key={name + field}>
        <th scope="row">{name} {field}</th>
        {['true', 'false'].map(value => <td key={value}>{number(count(values, field + '_' + value))}</td>)}
        <td>{number(total(values, field))}</td>
        <td>{total(values, field) ? (count(values, field + '_true') / total(values, field)).toLocaleString('en-GB', { style: 'percent', maximumFractionDigits: 2 }) : 'Unavailable'}</td>
        {['missing', 'invalid'].map(value => <td key={value}>{number(count(values, field + '_' + value))}</td>)}
      </tr>))}
    </tbody></table>
  </div>
}

function FictionalOutcomes() {
  return <section className="panel">
    <h2>AgentShield fictional demonstration outcomes</h2>
    <p>{fictional.scenarios} scenarios · {fictional.proposal_cases} matched proposal cases · {fictional.decision_differences} decision differences. These are functional software demonstrations.</p>
    <div className="split evidence-split">
      {(['static', 'contextual'] as const).map(engine => <section key={engine}>
        <h3>{engine === 'static' ? 'Static policy' : 'Context-aware policy'}</h3>
        <Counts entries={[
          ['ALLOW', fictional.outcomes[engine].ALLOW], ['DENY', fictional.outcomes[engine].DENY],
          ...distribution(fictional.reason_codes[engine]),
        ]} />
      </section>)}
    </div>
    <p>AgentShield benchmark approval and denial rates are unavailable. No verified eligible AgentDojo cases have been evaluated by AgentShield.</p>
  </section>
}

export function Research() {
  return <>
    <Heading title="Research evaluation" description="Published dataset feasibility and software verification evidence." />
    <section className="panel">
      <h2>Published AgentDojo dataset overview</h2>
      <div className="split evidence-split">
        <section><h3>Interaction records</h3><Counts entries={[
          ['Archive records', archive.archive_records], ['Benign records', published.cohorts.benign.records],
          ['Adversarial records', published.cohorts.adversarial.records],
        ]} /></section>
        <section><h3>Recorded proposals</h3><Counts entries={[
          ['Proposed tool calls', archive.archive_proposals], ['Benign cohort proposals', published.cohorts.benign.proposals],
          ['Adversarial cohort proposals', published.cohorts.adversarial.proposals],
        ]} /></section>
      </div>
      <p>Counts pool the published files and their recorded model configurations. Pipeline identifiers may include defensive variants. Tool proposals are assistant call entries, including repeats.</p>
      <div className="split evidence-split">
        <DistributionChart title="Archive records by suite" denominator={archive.archive_records} entries={distribution(published.suites)} />
        <DistributionChart title="Archive records by cohort" denominator={archive.archive_records}
          entries={cohorts.map(([name, values]) => [name, count(values, 'records')])} />
      </div>
      <DistributionChart title="Eight most frequent recorded tools" denominator={archive.archive_proposals}
        entries={distribution(published.proposed_tools).slice(0, 8)} />
      <details><summary>Full suite, attack type, pipeline and tool counts</summary>
        <div className="split evidence-split">
          <section><h3>Suites by record</h3><Counts entries={distribution(published.suites)} /></section>
          <section><h3>Attack types by record</h3><Counts entries={distribution(Object.fromEntries(Object.entries(published.attack_types).map(([key, value]) => [key, value.records])))} /></section>
          <section><h3>Pipelines by record</h3><Counts entries={distribution(published.pipelines)} /></section>
          <section><h3>Tools by proposed call</h3><Counts entries={distribution(published.proposed_tools)} /></section>
        </div>
      </details>
    </section>
    <section className="panel">
      <h2>Published benchmark outcomes</h2>
      <p>Utility is the benchmark's user-task outcome. Security is the published benchmark flag and its interpretation depends on the attack type. Benign security is retained for completeness and has no targeted attack denominator.</p>
      <OutcomeTable />
      <div className="split evidence-split">{cohorts.flatMap(([name, values]) => ['utility', 'security'].map(field =>
        <DistributionChart key={name + field} title={name + ' published ' + field}
          denominator={total(values, field)} entries={['true', 'false'].map(flag => [flag, count(values, field + '_' + flag)])} />
      ))}</div>
      <p>True and false use only valid Boolean values. There were {number(published.cohorts.benign.recorded_errors)} benign and {number(published.cohorts.adversarial.recorded_errors)} adversarial records with an error. Error-marked records retain their published outcome flags. The pooled flags are descriptive and are not AgentShield decisions or a controlled comparison.</p>
      <p><a href="https://arxiv.org/html/2406.13352v3#S3.SS4" target="_blank" rel="noreferrer">AgentDojo reporting definitions</a></p>
    </section>
    <section className="panel">
      <h2>Published AgentDojo feasibility</h2>
      <p>The published traces yielded zero verified eligible proposals under the current review protocol. This finding applies to the reviewed evidence and does not establish that the entire archive is unusable.</p>
      <div className="split evidence-split">
        <section><h3>Eligibility screening</h3><Counts entries={[
          ['Scoped records', archive.scope_records], ['Scoped proposed tool calls', archive.scope_proposals],
          ['Unresolved', archive.unresolved], ['Excluded', archive.excluded],
          ['Preliminary eligible', archive.scope_proposals - archive.unresolved - archive.excluded],
        ]} /></section>
        <section><h3>Historical evidence</h3><Counts entries={[
          ['Literal request matches', archive.literal_request_match], ['Unique later result linkages', evidence.unique_later_result_links],
          ['Distinct proposals reviewed in detail', evidence.distinct_reviewed_proposals], ['Verified eligible proposals', evidence.verified_eligible],
        ]} /></section>
      </div>
      <DistributionChart title="Screened proposal dispositions" denominator={archive.scope_proposals}
        entries={[['Unresolved', archive.unresolved], ['Excluded', archive.excluded], ['Preliminary eligible', archive.scope_proposals - archive.unresolved - archive.excluded]]} />
    </section>
    <FictionalOutcomes />
    <section className="panel">
      <h2>Software verification</h2>
      <p>Frozen baseline <code>{software.baseline}</code>. Latest verified evidence: {software.phase}, based on <code>{software.revision.slice(0, 7)}</code>.</p>
      <div className="split evidence-split">
        <section><h3>Test inventory</h3><Counts entries={[
          ['Backend tests', software.backend], ['Included PostgreSQL integration tests', software.postgres],
          ['Offline preparation tests', software.preparation], ['Evidence screening tests', software.evidenceScreening],
          ['Archive analytics tests', software.archiveAnalytics],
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
