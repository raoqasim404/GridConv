import { useEffect, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import Icon from './Icon.jsx'

const NAV = [
  { id: 'overview', label: 'Overview', icon: 'dashboard', count: null },
  { id: 'experiments', label: 'Experiments', icon: 'chart', count: '02' },
  { id: 'cluster', label: 'GPU cluster', icon: 'network', count: null },
  { id: 'guide', label: 'Project guide', icon: 'book', count: null },
]

function Logo() {
  return (
    <span className="logo">
      <svg viewBox="0 0 32 32" aria-hidden="true">
        <defs>
          <linearGradient id="lg-lime" x1="0" y1="1" x2="1" y2="0">
            <stop offset="0" stopColor="#e9ff9b" />
            <stop offset="1" stopColor="#b6d94a" />
          </linearGradient>
          <linearGradient id="lg-violet" x1="0" y1="1" x2="1" y2="0">
            <stop offset="0" stopColor="#cfc8ff" />
            <stop offset="1" stopColor="#7d6fe0" />
          </linearGradient>
        </defs>
        <path d="M10.5 20.5 21 11" stroke="rgba(255,255,255,.55)" strokeWidth="1.3" strokeLinecap="round" />
        <path d="M13 22h7" stroke="rgba(255,255,255,.22)" strokeWidth="1.3" strokeLinecap="round" />
        <circle cx="9" cy="22" r="3.1" fill="url(#lg-lime)" />
        <circle cx="22.5" cy="9.5" r="3.1" fill="url(#lg-violet)" />
        <circle cx="23" cy="22" r="1.7" fill="rgba(255,255,255,.45)" />
      </svg>
    </span>
  )
}

export function Sidebar({ view, setView, onToast }) {
  return (
    <aside className="sidebar">
      <a
        className="brand"
        href="#overview"
        onClick={(e) => {
          e.preventDefault()
          setView('overview')
        }}
      >
        <Logo />
        <span className="brand-copy">
          <span className="brand-name">parallax</span>
          <span className="brand-sub">distributed lab</span>
        </span>
      </a>

      <button className="workspace-switch" onClick={() => onToast('Workspace: PyTorch workshop · personal')}>
        <span className="workspace-avatar">P</span>
        <span className="workspace-label">
          <strong>PyTorch workshop</strong>
          <small>Personal workspace</small>
        </span>
        <Icon name="down" size={14} />
      </button>

      <div className="nav-label">Workspace</div>
      <nav className="nav-list">
        {NAV.map((n) => (
          <button
            key={n.id}
            className={`nav-item ${view === n.id ? 'active' : ''}`}
            onClick={() => setView(n.id)}
            aria-current={view === n.id ? 'page' : undefined}
          >
            <span className="nav-ico">
              <Icon name={n.icon} size={17} />
            </span>
            <span>{n.label}</span>
            {n.count && <b className="nav-count">{n.count}</b>}
            {view === n.id && (
              <motion.span
                layoutId="nav-pill"
                className="nav-pill"
                transition={{ type: 'spring', stiffness: 420, damping: 34 }}
              />
            )}
          </button>
        ))}
      </nav>

      <div className="side-divider" />
      <div className="nav-label">Account</div>
      <nav className="nav-list">
        <button className="nav-item" onClick={() => onToast('Settings live in the desktop app build.')}>
          <span className="nav-ico">
            <Icon name="settings" size={17} />
          </span>
          <span>Settings</span>
        </button>
      </nav>

      <div className="sidebar-spacer" />

      <div className="side-tip">
        <div className="tip-heading">
          <Icon name="sparkles" size={14} />
          Training note
        </div>
        <p>
          DistributedSampler shards your dataset. Call <code>set_epoch()</code> before each epoch so the
          shuffle actually changes.
        </p>
        <button className="tip-link" onClick={() => setView('guide')}>
          Read the guide <Icon name="arrow" size={12} />
        </button>
      </div>

      <div className="profile">
        <span className="avatar">ML</span>
        <span className="profile-copy">
          <b>My workspace</b>
          <small>Interactive demo</small>
        </span>
        <button aria-label="Profile options" onClick={() => onToast('Signed in as a local demo profile.')}>
          <span className="dots">
            <i />
            <i />
            <i />
          </span>
        </button>
      </div>
    </aside>
  )
}

const TITLES = {
  overview: 'Overview',
  experiments: 'Experiments',
  cluster: 'GPU cluster',
  guide: 'Project guide',
}

export function Topbar({ view, onHelp }) {
  return (
    <header className="topbar">
      <div className="crumbs">
        <span>Workspace</span>
        <Icon name="chevron" size={12} />
        <span className="crumb-current">{TITLES[view]}</span>
      </div>
      <div className="top-actions">
        <span className="connection" title="Front-end demo — reference data from README.md">
          <i />
          Reference data
        </span>
        <button className="icon-button" aria-label="About this lab" onClick={onHelp}>
          <Icon name="help" size={15} />
        </button>
        <span className="top-avatar">ML</span>
      </div>
    </header>
  )
}

export function Toast({ msg }) {
  return (
    <AnimatePresence>
      {msg && (
        <motion.div
          key={msg.id}
          className="toast"
          initial={{ opacity: 0, y: 18, scale: 0.96 }}
          animate={{ opacity: 1, y: 0, scale: 1 }}
          exit={{ opacity: 0, y: 10, scale: 0.97 }}
          transition={{ duration: 0.32, ease: [0.22, 1, 0.36, 1] }}
          role="status"
        >
          <Icon name="check" size={14} />
          {msg.text}
        </motion.div>
      )}
    </AnimatePresence>
  )
}

export function MobileNav({ view, setView }) {
  return (
    <nav className="mobile-nav" aria-label="Mobile navigation">
      {NAV.map((n) => (
        <button key={n.id} className={view === n.id ? 'on' : ''} onClick={() => setView(n.id)}>
          <Icon name={n.icon} size={18} />
          <span>{n.label.split(' ')[0]}</span>
        </button>
      ))}
    </nav>
  )
}
