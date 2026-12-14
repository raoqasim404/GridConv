import { useState } from 'react'
import { motion } from 'framer-motion'
import Icon from '../components/Icon.jsx'
import TopologyScene from '../components/TopologyScene.jsx'
import { useReveal } from '../hooks.js'
import { ticks } from '../data.js'

const RANKS = [
  {
    rank: 0,
    role: 'coordinator',
    device: 'cuda:0',
    color: '#d6f36a',
    shards: 'MNIST 0–29 999 (even offset)',
    state: 'ready',
  },
  {
    rank: 1,
    role: 'worker',
    device: 'cuda:1',
    color: '#a99cff',
    shards: 'MNIST 30 000–59 999',
    state: 'ready',
  },
]

function RankList({ active, setActive }) {
  return (
    <div className="rank-list">
      {RANKS.map((r) => (
        <motion.button
          key={r.rank}
          className={`rank-row ${active === r.rank ? 'on' : ''}`}
          onMouseEnter={() => setActive(r.rank)}
          onFocus={() => setActive(r.rank)}
          onMouseLeave={() => setActive(null)}
          whileHover={{ x: 3 }}
          transition={{ type: 'spring', stiffness: 400, damping: 30 }}
        >
          <span className="rank-badge mono" style={{ borderColor: r.color, color: r.color }}>
            {r.rank}
          </span>
          <span className="rank-copy">
            <b>
              Rank {r.rank} <em>· {r.role}</em>
            </b>
            <small className="mono">{r.device}</small>
          </span>
          <span className="rank-state" style={{ color: r.color }}>
            <i style={{ background: r.color }} />
            {r.state}
          </span>
        </motion.button>
      ))}
    </div>
  )
}

export default function Cluster() {
  const reveal = useReveal()
  const [active, setActive] = useState(null)

  return (
    <div className="view" ref={reveal}>
      <div className="page-head">
        <div>
          <div className="eyebrow">
            <i />
            Distributed runtime
          </div>
          <h1>
            Worker <span className="grad-text">topology</span>
          </h1>
          <p className="page-sub">
            Two replicas, one process group. Hover a rank to isolate it — or drag the scene to orbit.
          </p>
        </div>
        <span className="chip tone-amber">illustrative · no hardware attached</span>
      </div>

      <div className="topo-wrap reveal">
        <div className="topo-stage panel">
          <div className="topo-3d">
            <TopologyScene />
          </div>
          <div className="topo-overlay">
            <div className="topo-badge">
              <span className="live-dot" />
              nccl ring · 2 peers
            </div>
            <div className="topo-legend">
              <span>
                <i style={{ background: '#d6f36a' }} /> rank 0
              </span>
              <span>
                <i style={{ background: '#a99cff' }} /> rank 1
              </span>
              <span>
                <i style={{ background: '#6ee7e0' }} /> all-reduce
              </span>
            </div>
          </div>
          <div className="topo-corner tl" />
          <div className="topo-corner tr" />
          <div className="topo-corner bl" />
          <div className="topo-corner br" />
        </div>

        <aside className="topo-side">
          <article className="panel side-panel">
            <h2>
              Process group
              <span className="card-kicker">from ddp_main.py init</span>
            </h2>
            <RankList active={active} setActive={setActive} />
            <div className="kv-list tight">
              {ticks.cluster.map((t) => (
                <div key={t.k}>
                  <span>{t.k}</span>
                  <b className="mono">{t.v}</b>
                </div>
              ))}
            </div>
          </article>

          <article className="panel side-panel">
            <h2>
              Per-rank shard
              <span className="card-kicker">DistributedSampler split</span>
            </h2>
            <div className="shard-viz">
              {Array.from({ length: 28 }).map((_, i) => (
                <motion.span
                  key={i}
                  initial={{ opacity: 0, scale: 0.4 }}
                  whileInView={{ opacity: 1, scale: 1 }}
                  viewport={{ once: true }}
                  transition={{ delay: i * 0.018, duration: 0.4 }}
                  style={{
                    background: active == null ? (i % 2 ? '#a99cff' : '#d6f36a') : (i % 2) === active ? RANKS[i % 2].color : '#232838',
                  }}
                />
              ))}
            </div>
            <p className="side-note">
              60 000 training images split into two disjoint shards. Each epoch calls{' '}
              <code>set_epoch()</code> so the permutation changes.
            </p>
          </article>
        </aside>
      </div>

      <div className="rank-cards">
        {RANKS.map((r) => (
          <article
            key={r.rank}
            className="panel rank-card spot reveal"
            style={{ '--accent': r.color }}
            onMouseEnter={() => setActive(r.rank)}
            onMouseLeave={() => setActive(null)}
          >
            <div className="rank-card-top">
              <span className="rank-badge big mono" style={{ borderColor: r.color, color: r.color }}>
                {r.rank}
              </span>
              <div>
                <h3>
                  {r.device} <em>· {r.role}</em>
                </h3>
                <small className="mono">{r.shards}</small>
              </div>
              <span className="chip tone-green">{r.state}</span>
            </div>
            <div className="util-rows">
              {[
                { k: 'Utilisation', v: r.rank === 0 ? 71 : 68 },
                { k: 'Memory', v: r.rank === 0 ? 42 : 39 },
                { k: 'All-reduce', v: r.rank === 0 ? 26 : 24 },
              ].map((u) => (
                <div key={u.k}>
                  <div className="util-top">
                    <span>{u.k}</span>
                    <b className="mono">{u.v}%</b>
                  </div>
                  <div className="bar slim">
                    <motion.i
                      initial={{ width: 0 }}
                      whileInView={{ width: `${u.v}%` }}
                      viewport={{ once: true }}
                      transition={{ duration: 1, ease: [0.22, 1, 0.36, 1] }}
                      style={{ background: r.color }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </article>
        ))}

        <article className="panel note-card reveal">
          <span className="note-ico">
            <Icon name="waves" size={18} />
          </span>
          <h3>What actually syncs</h3>
          <p>
            DDP registers autograd hooks per parameter. When a bucket of gradients is ready it is all-reduced
            across ranks — overlapping communication with the backward pass. Nothing else crosses the wire.
          </p>
          <div className="kv-list tight">
            <div>
              <span>buckets</span>
              <b className="mono">auto</b>
            </div>
            <div>
              <span>overlap</span>
              <b className="mono">backward</b>
            </div>
            <div>
              <span>backend</span>
              <b className="mono">nccl</b>
            </div>
          </div>
        </article>
      </div>
    </div>
  )
}
