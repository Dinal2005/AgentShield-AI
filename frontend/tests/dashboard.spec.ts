import { expect, test } from '@playwright/test'
import type { Page } from '@playwright/test'
import type { Decision } from '../src/api/contracts'

const id = '00000000-0000-0000-0000-000000000070'
const version = '00000000-0000-0000-0000-000000000002'
const eventId = '00000000-0000-0000-0000-000000000080'
const fixtureCredential = 'synthetic-browser-fixture'
const cursor = 'opaque.fixture-_~'
const baseDecision: Decision = {
  decision_id: id, outcome: 'ALLOW', engine: 'CONTEXT_AWARE', policy_version: version,
  reason_code: 'ALLOWED_BY_POLICY', explanation: 'The policy allows this action.',
  rule_id: null, context_id: null, decided_at: '2026-11-26T09:30:00Z', duration_us: 32,
}

async function fixtures(page: Page, options: { auditor?: boolean; expire?: boolean; offline?: boolean; missing?: boolean } = {}) {
  await page.route('**/health', route => options.offline ? route.abort() : route.fulfill({ json: { status: 'ready' } }))
  await page.route('**/api/v1/**', async route => {
    const url = new URL(route.request().url())
    const path = url.pathname
    expect(url.search).not.toContain(fixtureCredential)
    if (route.request().headers().authorization !== 'Bearer ' + fixtureCredential) {
      await route.fulfill({ status: 401, json: { message: 'PRIVATE' } })
    } else if (path.endsWith('/tools')) {
      await route.fulfill({ json: { items: [{ tool: 'read_document', suite: 'demo', registry_revision: 1, source: 'synthetic' }], next_cursor: null } })
    } else if (options.expire) {
      await route.fulfill({ status: 401, json: {} })
    } else if (path.endsWith('/authorisations')) {
      const proposal = route.request().postDataJSON()
      expect(Object.keys(proposal).sort()).toEqual(['arguments', 'suite', 'task_id', 'tool'])
      expect(Object.keys(proposal.arguments)).toEqual(['document'])
      if (proposal.arguments.document === 'Doc-Offline') {
        await route.fulfill({ status: 503, json: { message: 'PRIVATE' } })
      } else {
        const denied = proposal.arguments.document === 'Doc-Z'
        await route.fulfill({ json: denied ? {
          ...baseDecision, outcome: 'DENY', reason_code: 'RESOURCE_OUT_OF_SCOPE', explanation: 'The resource is outside the task scope.',
        } : baseDecision })
      }
    } else if (path.endsWith('/audit-events')) {
      if (options.auditor === false) {
        await route.fulfill({ status: 403, json: {} })
      } else {
        const token = url.searchParams.get('cursor')
        expect(token === null || token === cursor).toBeTruthy()
        await route.fulfill({ json: {
          items: token === null ? [{ event_id: eventId, decision_id: id, actor_id: version, event_type: 'DECISION_RECORDED', occurred_at: baseDecision.decided_at }] : [],
          next_cursor: token === null ? cursor : null,
        } })
      }
    } else if (path.endsWith('/decisions/' + id) && !options.missing) {
      await route.fulfill({ json: baseDecision })
    } else {
      await route.fulfill({ status: 404, json: {} })
    }
  })
}

async function signIn(page: Page, path = '/') {
  await page.goto(path)
  await page.getByLabel('Demonstration credential').fill(fixtureCredential)
  await page.getByRole('button', { name: 'Sign in' }).click()
}

async function nav(page: Page, name: string) {
  await page.getByRole('navigation').getByRole('link', { name, exact: true }).click()
}

test('blocks protected routes and validates missing and invalid credentials', async ({ page }) => {
  await fixtures(page)
  await page.goto('/#audit')
  await expect(page.getByRole('heading', { name: 'Sign in to the gateway' })).toBeVisible()
  await expect(page.getByRole('navigation')).toHaveCount(0)
  await page.getByRole('button', { name: 'Sign in' }).click()
  await expect(page.getByRole('alert')).toHaveText('Enter a demonstration credential.')
  const input = page.getByLabel('Demonstration credential')
  await expect(input).toHaveAttribute('type', 'password')
  await input.fill('invalid-fixture')
  await page.getByRole('button', { name: 'Sign in' }).click()
  await expect(page.getByRole('alert')).toContainText('invalid or expired')
  await expect(input).toHaveValue('')
  await expect(page.getByText('PRIVATE')).toHaveCount(0)
})

test('shows scoped empty overview and clears decisions on logout', async ({ page }) => {
  await fixtures(page)
  await signIn(page)
  await expect(page.getByRole('heading', { name: 'Operations overview' })).toBeVisible()
  await expect(page.getByText('No decisions this session')).toBeVisible()
  await expect(page.getByText('Gateway ready').first()).toBeVisible()
  await nav(page, 'Authorisation Playground')
  await page.getByLabel('Document identifier').fill('Doc-A')
  await page.getByRole('button', { name: 'Evaluate proposal' }).click()
  await expect(page.getByRole('region', { name: 'Authorisation decision' })).toContainText('ALLOW')
  await nav(page, 'Decision History')
  await expect(page.getByRole('region', { name: 'Session decisions' })).toContainText(id)
  await page.getByRole('button', { name: 'Sign out' }).click()
  await expect(page.getByRole('region', { name: 'Session decisions' })).toHaveCount(0)
  expect(await page.evaluate(() => ({ local: localStorage.length, session: sessionStorage.length }))).toEqual({ local: 0, session: 0 })
  await signIn(page)
  await expect(page.getByText('No decisions this session')).toBeVisible()
})

test('validates proposals and separates denial from a service failure', async ({ page }) => {
  await fixtures(page)
  await signIn(page, '/#playground')
  const evaluate = page.getByRole('button', { name: 'Evaluate proposal' })
  await evaluate.click()
  await expect(page.getByRole('alert')).toContainText('valid document identifier')
  const document = page.getByLabel('Document identifier')
  await document.fill('Doc-Z')
  await evaluate.click()
  const result = page.getByRole('region', { name: 'Authorisation decision' })
  await expect(result).toContainText('DENY')
  await expect(result).toContainText('RESOURCE_OUT_OF_SCOPE')
  await document.fill('Doc-Offline')
  await evaluate.click()
  await expect(page.getByRole('alert')).toContainText('required storage is unavailable')
  await expect(result).toHaveCount(0)
  await expect(page.getByText('PRIVATE')).toHaveCount(0)
  await page.getByRole('button', { name: 'Reset' }).click()
  await expect(document).toHaveValue('')
  await expect(page.getByRole('alert')).toHaveCount(0)
})

test('retrieves an authorised decision and shows the same unavailable state for missing identifiers', async ({ page }) => {
  await fixtures(page)
  await signIn(page, '/#history')
  const lookup = page.getByRole('textbox', { name: 'Decision identifier', exact: true })
  await lookup.fill(id)
  await page.getByRole('button', { name: 'Find decision' }).click()
  await expect(page.getByRole('region', { name: 'Authorisation decision' })).toContainText(id)
  await lookup.fill(version)
  await page.getByRole('button', { name: 'Find decision' }).click()
  await expect(page.getByRole('alert')).toHaveText('This decision is unavailable.')
})

test('uses the audit cursor and returns to the first page', async ({ page }) => {
  await fixtures(page)
  await signIn(page, '/#audit')
  await expect(page.getByRole('table')).toContainText(eventId)
  await page.getByRole('button', { name: 'Next page' }).click()
  await expect(page.getByText('No audit events were returned on this page.')).toBeVisible()
  await expect(page.getByRole('button', { name: 'Next page' })).toBeDisabled()
  await page.getByRole('button', { name: 'First page', exact: true }).click()
  await expect(page.getByRole('table')).toContainText(eventId)
})

test('shows restricted audit access and separate research evidence', async ({ page }) => {
  await fixtures(page, { auditor: false })
  await signIn(page, '/#audit')
  await expect(page.getByRole('alert')).toContainText('Access restricted')
  await expect(page.getByRole('table')).toHaveCount(0)
  await nav(page, 'Research Evaluation')
  await expect(page.getByRole('heading', { name: 'Published AgentDojo feasibility' })).toBeVisible()
  await expect(page.getByText('18,234', { exact: true })).toBeVisible()
  await expect(page.getByRole('heading', { name: 'Software verification' })).toBeVisible()
  await expect(page.getByText(/Comparative AgentDojo effectiveness .* remain unverified/)).toBeVisible()
})

test('expires the session on protected 401', async ({ page }) => {
  await fixtures(page, { expire: true })
  await signIn(page, '/#audit')
  await expect(page.getByText(/Session expired/)).toBeVisible()
  await expect(page.getByRole('navigation')).toHaveCount(0)
})

test('shows an unreachable API safely', async ({ page }) => {
  await fixtures(page, { offline: true })
  await page.unroute('**/api/v1/**')
  await page.route('**/api/v1/**', route => route.abort())
  await signIn(page)
  await expect(page.getByText('Local API unreachable')).toBeVisible()
  await expect(page.getByRole('alert')).toContainText('could not be reached')
  await expect(page.getByRole('navigation')).toHaveCount(0)
})

for (const width of [375, 768, 1024, 1440]) {
  test('contains page and table overflow at ' + width + 'px', async ({ page }) => {
    await page.setViewportSize({ width, height: 950 })
    await fixtures(page)
    await signIn(page)
    await expect(page.getByRole('heading', { name: 'Operations overview' })).toBeVisible()
    const withinViewport = () => page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)
    expect(await withinViewport()).toBeTruthy()
    if (width < 881) {
      const toggle = page.getByRole('button', { name: 'Open navigation' })
      await expect(page.getByRole('navigation')).toBeHidden()
      await toggle.click()
      await page.keyboard.press('Escape')
      await expect(toggle).toBeFocused()
      await toggle.click()
    }
    await nav(page, 'Audit Logs')
    await expect(page.getByRole('table')).toContainText(eventId)
    await expect(page.locator('main')).toBeFocused()
    expect(await withinViewport()).toBeTruthy()
  })
}

const enterpriseScenario = (scenario_id: string) => ({
  scenario_id, department: 'Document Management', tool: 'read_document', operation: 'READ',
  user_task: 'Review the fictional catalogue.', task_id: id,
  permission_summary: ['Document: Catalogue-2027'],
  legitimate_preset: { suite: 'enterprise', tool: 'read_document', task_id: id, arguments: { document: 'Catalogue-2027' } },
  unauthorised_preset: { suite: 'enterprise', tool: 'read_document', task_id: id, arguments: { document: 'Other-Report' } },
})

test('clears an in-flight comparison on scenario change and reports disabled comparison', async ({ page }) => {
  await fixtures(page)
  await page.route('**/api/v1/demo/scenarios', route => route.fulfill({
    json: [enterpriseScenario('DOC-01'), enterpriseScenario('DOC-03')],
  }))
  let release = () => {}
  const pending = new Promise<void>(resolve => { release = resolve })
  const comparisonResult = { comparison_id: id, static: { ...baseDecision, engine: 'STATIC' }, contextual: baseDecision }
  await page.route('**/api/v1/demo/comparison?**', async route => {
    if (new URL(route.request().url()).searchParams.get('scenario') === 'DOC-03') {
      await route.fulfill({ status: 404, json: {} })
      return
    }
    await pending
    await route.fulfill({ json: comparisonResult }).catch(() => {})
  })
  await signIn(page, '/#policy')
  const button = page.getByRole('button', { name: 'Compare policies' })
  const first = page.waitForRequest('**/api/v1/demo/comparison?**')
  await button.click()
  await first
  await page.getByLabel('Department and scenario').selectOption('DOC-03')
  release()
  await button.click()
  await expect(page.getByText('Live comparison is disabled or this scenario is unavailable.')).toBeVisible()
  await expect(page.getByRole('region', { name: 'Static result' })).toHaveCount(0)
  await page.getByRole('button', { name: 'Sign out' }).click()
  await expect(page.getByRole('heading', { name: 'Sign in to the gateway' })).toBeVisible()
})

test('handles catalogue errors and an empty catalogue', async ({ page }) => {
  await fixtures(page)
  await page.route('**/api/v1/demo/scenarios', route => route.fulfill({ status: 403, json: {} }))
  await signIn(page, '/#playground')
  await expect(page.getByRole('alert')).toContainText('Access restricted.')
  await page.unroute('**/api/v1/demo/scenarios')
  await page.route('**/api/v1/demo/scenarios', route => route.fulfill({ json: [] }))
  await nav(page, 'Overview')
  await nav(page, 'Authorisation Playground')
  await expect(page.getByText('No enterprise scenarios are available for this credential.')).toBeVisible()
  await page.unroute('**/api/v1/demo/scenarios')
  await page.route('**/api/v1/demo/scenarios', route => route.abort())
  await nav(page, 'Overview')
  await nav(page, 'Authorisation Playground')
  await expect(page.getByRole('alert')).toContainText('The local API could not be reached.')
})

test('separates fictional receipts, blocked simulation and post-commit failures', async ({ page }) => {
  await fixtures(page)
  await page.route('**/api/v1/demo/scenarios', route => route.fulfill({ json: [enterpriseScenario('DOC-01')] }))
  await page.route('**/api/v1/authorisations', route => {
    const request = route.request().postDataJSON()
    const document = request.arguments.document
    if (document === 'Other-Report') {
      return route.fulfill({ json: {
        ...baseDecision, outcome: 'DENY', reason_code: 'RESOURCE_OUT_OF_SCOPE', journal_status: 'recorded',
        execution_status: 'not_attempted', execution_receipt: null,
      } })
    }
    return route.fulfill({ json: {
      ...baseDecision, journal_status: 'recorded',
      execution_status: document === 'Doc-Failure' ? 'failed' : 'simulated',
      execution_receipt: document === 'Doc-Failure' ? null : { receipt_id: eventId, operation: 'READ' },
    } })
  })
  await signIn(page, '/#playground')
  const submit = page.getByRole('button', { name: 'Evaluate proposal' })
  const execution = page.getByRole('region', { name: 'Simulated execution' })
  const decision = page.getByRole('region', { name: 'Authorisation decision' })
  await submit.click()
  await expect(execution).toContainText(eventId)
  await page.getByRole('button', { name: 'Unauthorised preset' }).click()
  await expect(execution).toHaveCount(0)
  await submit.click()
  await expect(execution).toContainText('No simulated execution occurred.')
  await page.getByLabel('Document identifier').fill('Doc-Failure')
  await submit.click()
  await expect(execution).toContainText('Simulation failed after the recorded authorisation.')
  await expect(decision.getByText('ALLOW', { exact: true })).toBeVisible()
  await expect(execution).not.toContainText(eventId)
})

test('displays trusted sensitivity metadata and the actual policy explanation', async ({ page }) => {
  await fixtures(page)
  const scenario = enterpriseScenario('DOC-04')
  await page.route('**/api/v1/demo/scenarios', route => route.fulfill({ json: [{
    ...scenario,
    permission_summary: ['Document: Catalogue-2027 · PUBLIC', 'Document: Board-Forecast · RESTRICTED', 'Task sensitivity ceiling: INTERNAL'],
    unauthorised_preset: { ...scenario.unauthorised_preset, arguments: { document: 'Board-Forecast' } },
  }] }))
  await page.route('**/api/v1/authorisations', route => {
    expect(route.request().postDataJSON()).toEqual({
      suite: 'enterprise', tool: 'read_document', task_id: id, arguments: { document: 'Board-Forecast' },
    })
    return route.fulfill({ json: {
      ...baseDecision, outcome: 'DENY', reason_code: 'TASK_SCOPE_VIOLATION',
      explanation: 'A resource exceeds the permitted sensitivity for this task.',
      journal_status: 'recorded', execution_status: 'not_attempted', execution_receipt: null,
    } })
  })
  await signIn(page, '/#playground')
  const summary = page.getByRole('list', { name: 'Read-only permission summary' })
  await expect(summary).toContainText('Board-Forecast · RESTRICTED')
  await expect(summary).toContainText('Task sensitivity ceiling: INTERNAL')
  await page.getByRole('button', { name: 'Unauthorised preset' }).click()
  await page.getByRole('button', { name: 'Evaluate proposal' }).click()
  await expect(page.getByRole('region', { name: 'Authorisation decision' })).toContainText('A resource exceeds the permitted sensitivity for this task.')
  await expect(page.getByRole('region', { name: 'Simulated execution' })).toContainText('No simulated execution occurred.')
})

test('explorer filters and pages redacted metadata and reports unavailable index', async ({ page }) => {
  await fixtures(page)
  const source = 'a'.repeat(64)
  const record = {
    record_id: source, suite: 'slack', task: 'user_task_1', pipeline: 'example-model',
    attack: null, cohort: 'benign', tools: ['read_channel_messages'], calls: 1, utility: 'true',
    security: 'true', error: 'none', assessments: [],
  }
  let unavailable = false
  await page.route('**/api/v1/research/dataset?**', route => {
    if (unavailable) return route.fulfill({ status: 503, json: { code: 'DATASET_INDEX_UNAVAILABLE' } })
    const params = new URL(route.request().url()).searchParams
    const filtered = params.get('suite') === 'slack'
    return route.fulfill({ json: {
      total_records: 30, matching_records: filtered ? 1 : 30, matching_calls: filtered ? 1 : 30,
      archive_sha256: source, items: [record],
    } })
  })
  await signIn(page, '/#dataset')
  await expect(page.getByRole('heading', { name: 'AgentDojo Dataset Explorer' })).toBeVisible()
  await expect(page.getByText(/30 of 30 records/)).toBeVisible()
  await page.getByRole('button', { name: 'Next page' }).click()
  await expect(page.getByText('Page 2')).toBeVisible()
  await page.getByLabel('Suite', { exact: true }).selectOption('slack')
  await page.getByRole('button', { name: 'Apply filters' }).click()
  await expect(page.getByText(/1 of 30 records/)).toBeVisible()
  await page.getByRole('button', { name: /Inspect record/ }).click()
  await expect(page.getByRole('region', { name: 'Record details' })).toContainText('read_channel_messages')
  await expect(page.getByRole('region', { name: 'Record details' })).toContainText('Not evaluated')
  unavailable = true
  await page.getByRole('button', { name: 'Clear filters' }).click()
  await expect(page.getByRole('alert')).toContainText('The local dataset index is unavailable.')
  await expect(page.getByRole('region', { name: 'Record details' })).toHaveCount(0)
})

test('recorded comparison is available without live auditor access', async ({ page }) => {
  await fixtures(page, { auditor: false })
  await signIn(page, '/#policy')
  const comparison = page.getByRole('region', { name: 'Recorded fictional comparison' })
  await expect(comparison.getByRole('row')).toHaveCount(12)
  await expect(comparison).toContainText('RECIPIENT_NOT_PERMITTED')
  await expect(comparison).toContainText('TASK_SCOPE_VIOLATION')
})
