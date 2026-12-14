import { useMemo, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import Icon from '../components/Icon.jsx'
import { referenceRuns } from '../data.js'
import { useReveal, copyText, useSpotlight } from '../hooks.js'

const LAUNCHERS = [
  { id: 'torchrun', label: 'torchrun', note: 'recommended' },
  { id: 'spawn', label: 'mp.spawn', note: 'legacy' },
]

export default function Experiments({ notify }) {
  const reveal = useReveal()
  const spot = useSpotlight()
  const [launcher, setLauncher] = useState('torchrun')
  const [procs, setProcs] = useState('2')
  const [epochs, setEpochs] = useState('3')
  const [batch, setBatch] = useState('32')
  const [gpus, setGpus] = useState('0,1')
  const [amp, setAmp] = useState(true)
  const [syncbn, setSyncbn] = useState(true)
  const [filter, setFilter] = useState('all')

  const rows = useMemo(
    () => referenceRuns.filter((r) => filter === 'all' || r.kind === filter),
    [filter]
  )

  const command = useMemo(() => {
    const file = launcher === 'torchrun' ? 'ddp_main_torchrun.py' : 'ddp_main.py'
    const pre = launcher === 'torchrun' ? `torchrun --standalone --nproc_per_node=${procs} ` : `python ${file} `
    const body =
      launcher === 'torchrun'
        ? `${file} --gpu ${gpus} -e ${epochs} -b ${batch}`
        : `--gpu ${gpus} -e ${epochs} -b ${batch}`
    const flags = amp ? '# AMP enabled (autocast + GradScaler)' : '# AMP disabled'
    const bn = syncbn ? '# SyncBatchNorm converted in DDP entrypoint' : '# BatchNorm left untouched'
    return `$ ${pre}\\\n  ${body}\n${flags}\n${bn}`
  }, [launcher, procs, epochs, batch, gpus, amp, syncbn])

  const est = useMemo(() => {
    const base = 22.72
    const perProc = Number(procs) >= 2 ? 30.82 : base
    const scale = Number(epochs) / 3
    const bScale = Number(batch) / 32
    return (perProc * scale) / Math.max(0.7, bScale * 0.92)
  }, [procs, epochs, batch])

  return (
    <div className="view" ref={reveal}>
      <div className="page-head">
        <div>
          <div className="eyebrow">
            <i />
            Run archive
          </div>
          <h1>
            Experi<span className="grad-text">ments</span>
          </h1>
          <p className="page-sub">
            Compare the repository's reference runs, then compose a launch command for a new one.
          </p>
        </div>
        <div className="head-actions">
          <button className="btn btn-ghost" onClick={() => notify('Filters reset.')}>
            <Icon name="reset" size={14} /> Reset view
          </button>
          <button
            className="btn btn-primary"
            onClick={() => notify('Launch is simulated — the demo builds the command only.')}
          >
            <Icon name="rocket" size={14} /> Queue run
          </button>
        </div>
      </div>

      {/* configurator */}
      <div className="grid-config reveal">
        <article ref={spot} className="panel config-card spot">
          <div className="card-head">
            <h2>
              Run configurator
              <span className="card-kicker">maps onto args in ddp_main_torchrun.py</span>
            </h2>
            <span className="chip tone-lime">draft</span>
          </div>

          <div className="seg-row">
            {LAUNCHERS.map((l) => (
              <button
                key={l.id}
                className={`seg-btn ${launcher === l.id ? 'on' : ''}`}
                onClick={() => setLauncher(l.id)}
              >
                <span className="mono">{l.label}</span>
                <small>{l.note}</small>
              </button>
            ))}
          </div>

          <div className="field-grid">
            <label className="field">
              <span>Processes / GPUs</span>
              <select value={procs} onChange={(e) => setProcs(e.target.value)}>
                <option value="1">1 process</option>
                <option value="2">2 processes</option>
                <option value="4">4 processes</option>
              </select>
            </label>
            <label className="field">
              <span>Epochs</span>
              <input
                type="number"
                min="1"
                max="99"
                value={epochs}
                onChange={(e) => setEpochs(e.target.value.replace(/[^0-9]/g, '').slice(0, 2) || '1')}
              />
            </label>
            <label className="field">
              <span>Batch / process</span>
              <select value={batch} onChange={(e) => setBatch(e.target.value)}>
                <option value="16">16</option>
                <option value="32">32</option>
                <option value="64">64</option>
                <option value="128">128</option>
              </select>
            </label>
            <label className="field">
              <span>CUDA devices</span>
              <input value={gpus} onChange={(e) => setGpus(e.target.value)} className="mono" />
            </label>
          </div>

          <div className="toggle-row">
            <div>
              <b>Automatic mixed precision</b>
              <small>autocast + GradScaler around the step</small>
            </div>
            <button
              className={`switch ${amp ? 'on' : ''}`}
              role="switch"
              aria-checked={amp}
              aria-label="Toggle AMP"
              onClick={() => setAmp((v) => !v)}
            >
              <i />
            </button>
          </div>
          <div className="toggle-row">
            <div>
              <b>SyncBatchNorm</b>
              <small>convert BN inside the DDP entrypoint</small>
            </div>
            <button
              className={`switch ${syncbn ? 'on' : ''}`}
              role="switch"
              aria-checked={syncbn}
              aria-label="Toggle SyncBatchNorm"
              onClick={() => setSyncbn((v) => !v)}
            >
              <i />
            </button>
          </div>

          <div className="est-row">
            <div>
              <small>estimated duration</small>
              <b className="mono">~{est.toFixed(1)}s</b>
            </div>
            <div>
              <small>effective batch</small>
              <b className="mono">{Number(batch) * Number(procs)}</b>
            </div>
            <div>
              <small>world size</small>
              <b className="mono">{String(Number(procs)).padStart(2, '0')}</b>
            </div>
          </div>
        </article>

        <article className="panel command-card">
          <div className="card-head">
            <h2>
              Generated command
              <span className="card-kicker">
                {launcher === 'torchrun' ? 'based on ddp_main_torchrun.py' : 'based on mp.spawn'}
              </span>
            </h2>
            <button
              className="btn btn-ghost btn-sm"
              onClick={() => {
                copyText(command)
                notify('Command copied to clipboard.')
              }}
            >
              <Icon name="copy" size={13} /> Copy
            </button>
          </div>
          <pre className="code">
            {command.split('\n').map((line, i) => (
              <span key={i} className={line.startsWith('$') ? 'code-cmd' : line.startsWith('#') ? 'code-comment' : ''}>
                {line}
                {'\n'}
              </span>
            ))}
          </pre>
          <p className="code-note">
            <Icon name="terminal" size={13} />
            The demo composes the string only — wire a backend to stream real metrics.
          </p>
        </article>
      </div>

      {/* run table */}
      <article className="panel table-card reveal">
        <div className="card-head">
          <h2>
            Run history
            <span className="card-kicker">MNIST · simple convnet · 3 epochs</span>
          </h2>
          <div className="filter-pills">
            {[
              { id: 'all', l: 'All' },
              { id: 'ddp', l: 'Distributed' },
              { id: 'base', l: 'Baseline' },
            ].map((f) => (
              <button
                key={f.id}
                className={filter === f.id ? 'on' : ''}
                onClick={() => setFilter(f.id)}
              >
                {f.l}
              </button>
            ))}
          </div>
        </div>

        <div className="table-scroll">
          <table className="runs">
            <thead>
              <tr>
                <th>Run</th>
                <th>Configuration</th>
                <th>Accuracy</th>
                <th>Duration</th>
                <th>Precision</th>
                <th>Source</th>
              </tr>
            </thead>
            <tbody>
              <AnimatePresence mode="sync">
                {rows.map((r) => (
                  <motion.tr
                    key={r.id}
                    initial={{ opacity: 0, y: 8 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: -8 }}
                    transition={{ duration: 0.3 }}
                  >
                    <td>
                      <span className="run-name">
                        <i style={{ background: r.color }} />
                        {r.name}
                      </span>
                    </td>
                    <td className="dim">{r.procs === 1 ? '1 GPU · FP32' : `${r.procs} procs · SyncBN`}</td>
                    <td className="mono strong">{r.accuracy.toFixed(2)}%</td>
                    <td className="mono">{r.duration.toFixed(2)}s</td>
                    <td>
                      <span className="chip tone-muted">{r.precision}</span>
                    </td>
                    <td>
                      <span className="src">
                        <i /> README reference
                      </span>
                    </td>
                  </motion.tr>
                ))}
              </AnimatePresence>
            </tbody>
          </table>
          {rows.length === 0 && <div className="empty">No reference run matches this filter.</div>}
        </div>
      </article>

      {/* comparison cards */}
      <div className="compare-grid">
        {referenceRuns.map((r) => (
          <article key={r.id} className="panel compare-card spot reveal" style={{ '--accent': r.color }}>
            <div className="compare-top">
              <span className="compare-mark">
                <Icon name={r.kind === 'ddp' ? 'network' : 'chip'} size={16} />
              </span>
              <span className="chip tone-muted">{r.tag}</span>
            </div>
            <h3>{r.short}</h3>
            <div className="big mono" style={{ color: r.color }}>
              {r.accuracy.toFixed(2)}
              <em>%</em>
            </div>
            <div className="compare-bars">
              <div>
                <span>accuracy</span>
                <div className="bar">
                  <motion.i
                    initial={{ width: 0 }}
                    whileInView={{ width: `${r.accuracy}%` }}
                    viewport={{ once: true }}
                    transition={{ duration: 1.1, ease: [0.22, 1, 0.36, 1] }}
                    style={{ background: r.color }}
                  />
                </div>
              </div>
              <div>
                <span>duration</span>
                <div className="bar">
                  <motion.i
                    initial={{ width: 0 }}
                    whileInView={{ width: `${(r.duration / 32) * 100}%` }}
                    viewport={{ once: true }}
                    transition={{ duration: 1.1, delay: 0.12, ease: [0.22, 1, 0.36, 1] }}
                    style={{ background: `${r.color}88` }}
                  />
                </div>
              </div>
            </div>
            <p>{r.note}</p>
          </article>
        ))}
      </div>
    </div>
  )
}
