import { Activity, Boxes, Database, FlaskConical, History as HistoryIcon, LayoutDashboard, ListChecks, LockKeyhole, LogOut, Menu, Scale, Server, ShieldCheck, X } from 'lucide-react'
import { useCallback, useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'
import { cancelled, displayError, health, localSession, Session } from './api/client'
import type { Decision, Tool } from './api/contracts'
import { DatasetExplorer } from './dataset'
import { Research } from './research'
import { Policies, System } from './information'
import { EnterprisePlayground } from './enterprise'
import { Audit, History, Overview, SUITE } from './operations'

const links = [
  { id: 'overview', name: 'Overview', Icon: LayoutDashboard },
  { id: 'playground', name: 'Authorisation Playground', Icon: ShieldCheck },
  { id: 'history', name: 'Decision History', Icon: HistoryIcon },
  { id: 'audit', name: 'Audit Logs', Icon: ListChecks },
  { id: 'policy', name: 'Policy Comparison', Icon: Scale },
  { id: 'research', name: 'Research Evaluation', Icon: FlaskConical },
  { id: 'dataset', name: 'AgentDojo Dataset Explorer', Icon: Database },
  { id: 'system', name: 'System Information', Icon: Server },
] as const

function route() {
  const [routeId, id = ''] = window.location.hash.slice(1).split('/')
  return { page: links.find(link => link.id === routeId) ?? links[0], id }
}

const statuses = {
  checking: 'Checking local API',
  ready: 'Gateway ready',
  unavailable: 'Gateway unavailable',
  offline: 'Local API unreachable',
}
type Readiness = keyof typeof statuses

function useReadiness() {
  const [status, setStatus] = useState<Readiness>('checking')
  const [revision, setRevision] = useState(0)
  const refresh = useCallback(() => { setStatus('checking'); setRevision(value => value + 1) }, [])
  useEffect(() => {
    const controller = new AbortController()
    let timer: ReturnType<typeof setTimeout>
    async function check() {
      try {
        const response = await health(controller.signal)
        if (!controller.signal.aborted) setStatus(response.status)
      } catch {
        if (!controller.signal.aborted) setStatus('offline')
      } finally {
        if (!controller.signal.aborted) timer = setTimeout(() => void check(), 20_000)
      }
    }
    void check()
    return () => { controller.abort(); clearTimeout(timer) }
  }, [revision])
  return { status, refresh }
}

function Brand() {
  return <div className="brand"><img src="./shield.svg" alt="" /><div><strong>AgentShield AI</strong><span>Security gateway</span></div></div>
}

function Status({ status }: { status: Readiness }) {
  return <span className={'status ' + status} role="status"><span className="status-dot" />{statuses[status]}</span>
}

function Login({ authenticate, status, expired }: {
  authenticate: (credential: string) => Promise<void>; status: Readiness; expired: boolean
}) {
  const input = useRef<HTMLInputElement>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const credential = input.current?.value.trim() ?? ''
    if (input.current) input.current.value = ''
    if (!credential) {
      setError('Enter a demonstration credential.')
      input.current?.focus()
      return
    }
    setError('')
    setBusy(true)
    try {
      await authenticate(credential)
    } catch (failure) {
      if (!cancelled(failure)) {
        setError(displayError(failure))
        input.current?.focus()
      }
    } finally {
      setBusy(false)
    }
  }

  return <main className="login"><section className="login-card" aria-labelledby="login-heading">
    <Brand /><div className="login-lock"><LockKeyhole size={23} aria-hidden="true" /></div>
    <h1 id="login-heading">Sign in to the gateway</h1>
    <p>Use a locally provisioned demonstration credential to access the authorisation dashboard.</p>
    {expired && <p className="notice" role="status">Session expired. Sign in again to continue.</p>}
    <form className="form" onSubmit={event => void submit(event)} noValidate>
      <label>Demonstration credential<input ref={input} type="password" required autoComplete="off" spellCheck={false} maxLength={4096} aria-describedby="sign-in-error" /></label>
      <div id="sign-in-error">{error && <p className="error" role="alert">{error}</p>}</div>
      <button className="primary" disabled={busy}>{busy ? 'Verifying credential…' : 'Sign in'}</button>
      {busy && <span className="sr-only" role="status">Verifying credential…</span>}
    </form>
    <div className="login-footer"><Status status={status} /><span>Local demonstration</span></div>
  </section></main>
}

function Workspace({ session, tools, logout, status, refresh }: {
  session: Session; tools: Tool[]; logout: () => void; status: Readiness; refresh: () => void
}) {
  const [current, setCurrent] = useState(route)
  const [mobileOpen, setMobileOpen] = useState(false)
  const [decisions, setDecisions] = useState<Decision[]>([])
  const main = useRef<HTMLElement>(null)
  const navToggle = useRef<HTMLButtonElement>(null)
  const nav = useRef<HTMLElement>(null)
  useEffect(() => {
    if (mobileOpen) nav.current?.querySelector<HTMLAnchorElement>('a[aria-current]')?.focus()
  }, [mobileOpen])
  useEffect(() => {
    function navigate() {
      setCurrent(route())
      setMobileOpen(false)
      main.current?.focus()
    }
    window.addEventListener('hashchange', navigate)
    main.current?.focus()
    return () => window.removeEventListener('hashchange', navigate)
  }, [])

  function record(item: Decision) {
    setDecisions(previous => [item, ...previous.filter(value => value.decision_id !== item.decision_id)].slice(0, 50))
  }

  const connectivity = statuses[status]
  const content = {
    overview: <Overview session={session} tools={tools} decisions={decisions} connectivity={connectivity} refresh={refresh} />,
    playground: <EnterprisePlayground session={session} tools={tools} record={record} />,
    history: <History key={current.id} session={session} decisions={decisions} initialId={current.id} />,
    audit: <Audit session={session} decisions={decisions} />,
    policy: <Policies session={session} />,
    research: <Research />,
    dataset: <DatasetExplorer session={session} />,
    system: <System connectivity={connectivity} refresh={refresh} local={session.local} />,
  }

  return <div className="workspace" onKeyDown={event => {
    if (event.key === 'Escape' && mobileOpen) { setMobileOpen(false); navToggle.current?.focus() }
  }}>
    <a href="#main-content" className="skip-link" onClick={event => { event.preventDefault(); main.current?.focus() }}>Skip to content</a>
    <aside className={'sidebar' + (mobileOpen ? ' open' : '')} id="sidebar">
      <Brand />
      <nav ref={nav} aria-label="Main navigation">{links.map(({ id, name, Icon }) => <a key={id} href={'#' + id} aria-current={current.page.id === id ? 'page' : undefined} onClick={() => {
        if (location.hash === '#' + id) { setMobileOpen(false); main.current?.focus() }
      }}><Icon size={18} aria-hidden="true" /><span>{name}</span></a>)}</nav>
      <div className="sidebar-foot"><Boxes size={18} aria-hidden="true" /><div><strong>Local workspace</strong><span>Demonstration environment</span></div></div>
    </aside>
    <div className="body">
      <header className="header"><div className="header-title">
        <button type="button" ref={navToggle} className="icon-button mobile-toggle" aria-label={mobileOpen ? 'Close navigation' : 'Open navigation'} aria-expanded={mobileOpen} aria-controls="sidebar" onClick={() => setMobileOpen(value => !value)}>{mobileOpen ? <X size={22} /> : <Menu size={22} />}</button>
        <Activity size={17} className="desktop-only" aria-hidden="true" /><span>{current.page.name}</span>
      </div><div className="header-actions">
        <Status status={status} /><span className="session-label"><LockKeyhole size={14} aria-hidden="true" />{session.local ? 'Local demo · Operator' : 'Signed in'}</span>
        <button className="icon-button" title="Sign out" aria-label="Sign out" onClick={logout}><LogOut size={18} /></button>
      </div></header>
      <main id="main-content" className="main" tabIndex={-1} ref={main}>
        {session.local && <p className="notice">Local demonstration mode · operator access</p>}
        {content[current.page.id]}
      </main>
    </div>
  </div>
}

export default function App() {
  const [active, setActive] = useState<{ session: Session; tools: Tool[] } | null>(null)
  const [expired, setExpired] = useState(false)
  const [checkingLocal, setCheckingLocal] = useState(true)
  const [logoutError, setLogoutError] = useState(false)
  const attemptedLocal = useRef(false)
  const current = useRef<Session | null>(null)
  const { status, refresh } = useReadiness()

  const close = useCallback(() => {
    current.current?.close()
    current.current = null
    setActive(null)
    history.replaceState(null, '', location.pathname + location.search)
  }, [])

  const authenticate = useCallback(async (credential: string, local = false) => {
    if (current.current) return
    let verified = false
    const session = new Session(credential, invalid => {
      if (verified && invalid === current.current) {
        close()
        setExpired(true)
      }
    }, local)
    current.current = session
    try {
      const result = await session.tools(SUITE)
      if (current.current === session) {
        verified = true
        setExpired(false)
        setActive({ session, tools: result.items })
        refresh()
      }
    } catch (failure) {
      session.close()
      if (current.current === session) current.current = null
      throw failure
    }
  }, [close, refresh])

  useEffect(() => {
    if (attemptedLocal.current) return
    attemptedLocal.current = true
    void localSession().then(async enabled => {
      if (enabled) await authenticate('', true)
    }).catch(() => {}).finally(() => setCheckingLocal(false))
  }, [authenticate])

  async function logout() {
    if (active?.session.local) {
      try {
        if (!await localSession(true)) setLogoutError(true)
      } catch {
        setLogoutError(true)
      }
    }
    setExpired(false)
    close()
  }

  if (checkingLocal && !active) return <main className="login"><p role="status">Checking local access…</p></main>
  if (!active) return <>
    {logoutError && <p className="notice" role="alert">Local session revocation could not be confirmed. It expires automatically.</p>}
    <Login authenticate={authenticate} status={status} expired={expired} />
  </>
  return <Workspace session={active.session} tools={active.tools} status={status} refresh={refresh} logout={() => void logout()} />
}
