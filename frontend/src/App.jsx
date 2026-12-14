import { useEffect, useState, useCallback, lazy, Suspense } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import Hero from './components/Hero.jsx'
import { Sidebar, Topbar, Toast, MobileNav } from './components/Chrome.jsx'
import Overview from './views/Overview.jsx'
import { useToast } from './hooks.js'

const Experiments = lazy(() => import('./views/Experiments.jsx'))
const Cluster = lazy(() => import('./views/Cluster.jsx'))
const Guide = lazy(() => import('./views/Guide.jsx'))

/* cursor-following glow + progress rail */
function CursorGlow() {
  useEffect(() => {
    if (window.matchMedia('(pointer: coarse)').matches) return
    const el = document.createElement('div')
    el.className = 'cursor-glow'
    document.body.appendChild(el)
    let x = window.innerWidth / 2
    let y = window.innerHeight / 2
    let tx = x
    let ty = y
    const onMove = (e) => {
      tx = e.clientX
      ty = e.clientY
    }
    let raf = 0
    const loop = () => {
      x += (tx - x) * 0.12
      y += (ty - y) * 0.12
      el.style.transform = `translate3d(${x - 220}px, ${y - 220}px, 0)`
      raf = requestAnimationFrame(loop)
    }
    window.addEventListener('pointermove', onMove)
    loop()
    return () => {
      window.removeEventListener('pointermove', onMove)
      cancelAnimationFrame(raf)
      el.remove()
    }
  }, [])
  return null
}

function ScrollProgress() {
  const [p, setP] = useState(0)
  useEffect(() => {
    const onScroll = () => {
      const h = document.documentElement.scrollHeight - window.innerHeight
      setP(h > 0 ? window.scrollY / h : 0)
    }
    onScroll()
    window.addEventListener('scroll', onScroll, { passive: true })
    return () => window.removeEventListener('scroll', onScroll)
  }, [])
  return (
    <div className="scroll-progress" aria-hidden="true">
      <i style={{ transform: `scaleX(${p})` }} />
    </div>
  )
}

export default function App() {
  const [view, setView] = useState('overview')
  const [msg, notify] = useToast()
  const [booted, setBooted] = useState(false)

  useEffect(() => {
    const t = setTimeout(() => setBooted(true), 40)
    return () => clearTimeout(t)
  }, [])

  const go = useCallback(
    (v) => {
      setView(v)
      window.scrollTo({ top: 0, behavior: 'smooth' })
    },
    []
  )

  /* hash routing so deep links work on Vercel */
  useEffect(() => {
    const read = () => {
      const h = window.location.hash.replace('#', '')
      if (['overview', 'experiments', 'cluster', 'guide'].includes(h)) setView(h)
    }
    read()
    window.addEventListener('hashchange', read)
    return () => window.removeEventListener('hashchange', read)
  }, [])

  useEffect(() => {
    window.history.replaceState(null, '', `#${view}`)
  }, [view])

  useEffect(() => {
    const onKey = (e) => {
      if (e.target.tagName === 'INPUT' || e.target.tagName === 'SELECT') return
      const order = ['overview', 'experiments', 'cluster', 'guide']
      if (e.key === 'ArrowRight' && e.altKey) go(order[(order.indexOf(view) + 1) % 4])
      if (e.key === 'ArrowLeft' && e.altKey) go(order[(order.indexOf(view) + 3) % 4])
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [view, go])

  return (
    <div className={`shell ${booted ? 'booted' : ''}`}>
      <CursorGlow />
      <ScrollProgress />
      <div className="boot-veil" aria-hidden="true" />

      <Sidebar view={view} setView={go} onToast={notify} />

      <div className="main">
        <Topbar
          view={view}
          onHelp={() =>
            notify('Parallax is a front-end lab for the GridConv DDP + AMP demo. Reference data from README.md.')
          }
        />

        {view === 'overview' && <Hero setView={go} />}

        <main className="page">

          <AnimatePresence mode="wait">
            <motion.div
              key={view}
              initial={{ opacity: 0, y: 18 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -12 }}
              transition={{ duration: 0.45, ease: [0.22, 1, 0.36, 1] }}
            >
              {view === 'overview' && <Overview setView={go} notify={notify} />}
              <Suspense fallback={<div className="skeleton" />}>
                {view === 'experiments' && <Experiments notify={notify} />}
                {view === 'cluster' && <Cluster />}
                {view === 'guide' && <Guide />}
              </Suspense>
            </motion.div>
          </AnimatePresence>

          <footer className="foot">
            <span>
              Parallax · a front-end for the <b>GridConv</b> PyTorch DDP + AMP example
            </span>
            <span className="foot-links">
              <a href="https://github.com/raoqasim404/GridConv" target="_blank" rel="noopener noreferrer">
                GitHub
              </a>
              <a href="https://pytorch.org/docs/stable/distributed.html" target="_blank" rel="noopener noreferrer">
                DDP docs
              </a>
              <span className="mono dim">alt + ←/→ to switch views</span>
            </span>
          </footer>
        </main>
      </div>

      <MobileNav view={view} setView={go} />
      <Toast msg={msg} />
    </div>
  )
}
