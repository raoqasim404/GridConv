import { useState } from 'react'
import { motion } from 'framer-motion'
import Icon from '../components/Icon.jsx'
import { Sparkline, TrainingChart, Gauge } from '../components/Charts.jsx'
import { highlights, lossCurves, accCurves, chartTicks, referenceRuns } from '../data.js'
import { useReveal, useCountUp, useSpotlight, useTilt } from '../hooks.js'

function MetricCard({ item, index }) {
  const spot = useSpotlight()
  const tilt = useTilt(5)
  const reveal = useReveal()
  const value = useCountUp(item.value ?? 0, { decimals: item.decimals ?? 0, duration: 1400 + index * 160 })
  const fmt = (n) =>
    new Intl.NumberFormat('en-US', {
      minimumFractionDigits: item.decimals ?? 0,
      maximumFractionDigits: item.decimals ?? 0,
      signDisplay: 'never',
    }).format(Math.abs(n))
  const display = item.text ? item.text : item.pad ? String(Math.round(Math.abs(value))).padStart(2, '0') : fmt(value)

  return (
    <div ref={reveal}>
      <article
        ref={spot}
        className="panel metric spot reveal"
        style={{ '--tone': item.color || 'var(--lime)' }}
      >
        <div className="metric-head">
          <span className="metric-label">
            <i className={`metric-ico tone-${item.tone}`}>
              <Icon name={item.icon} size={13} />
            </i>
            {item.label}
          </span>
          <Sparkline values={item.spark} color={item.lineColor || '#a99cff'} />
        </div>
        <div className="metric-value mono" ref={tilt}>
          {display}
          {item.suffix && <em>{item.suffix}</em>}
          {item.textSub && <em className="sub">{item.textSub}</em>}
        </div>
        <div className="metric-foot">
          <span className={`chip tone-${item.tone}`}>{item.tag}</span>
          <span>{item.foot}</span>
        </div>
      </article>
    </div>
  )
}

function Pipeline() {
  const stages = [
    { l: 'init_process_group', ms: 118, c: '#a99cff' },
    { l: 'set_epoch', ms: 42, c: '#6ee7e0' },
    { l: 'autocast fwd', ms: 236, c: '#d6f36a' },
    { l: 'scaled bwd', ms: 388, c: '#f0c46a' },
    { l: 'all-reduce', ms: 164, c: '#ff8f7a' },
    { l: 'optim step', ms: 88, c: '#a99cff' },
  ]
  const total = stages.reduce((a, s) => a + s.ms, 0)
  return (
    <div className="pipeline">
      <div className="pipeline-bar">
        {stages.map((s, i) => (
          <motion.span
            key={s.l}
            initial={{ width: 0, opacity: 0 }}
            whileInView={{ width: `${(s.ms / total) * 100}%`, opacity: 1 }}
            viewport={{ once: true }}
            transition={{ duration: 0.8, delay: 0.1 + i * 0.08, ease: [0.22, 1, 0.36, 1] }}
            style={{ background: s.c }}
            title={`${s.l} — ${s.ms}ms`}
          />
        ))}
      </div>
      <div className="pipeline-legend">
        {stages.map((s) => (
          <span key={s.l}>
            <i style={{ background: s.c }} />
            {s.l}
            <b className="mono">{s.ms}ms</b>
          </span>
        ))}
      </div>
    </div>
  )
}

export default function Overview({ setView, notify }) {
  const [mode, setMode] = useState('loss')
  const [run, setRun] = useState('ddp')
  const reveal = useReveal()
  const compare = { loss: lossCurves, accuracy: accCurves }

  const best = referenceRuns[0]

  return (
    <div className="view" ref={reveal}>
      {/* ---------- headline row ---------- */}
      <div className="page-head">
        <div>
          <div className="eyebrow">
            <i />
            Model training / distributed systems
          </div>
          <h1>
            Training <span className="grad-text">at a glance</span>
          </h1>
          <p className="page-sub">Your MNIST experiment, worker topology, and training health in one surface.</p>
        </div>
        <div className="head-actions">
          <button className="btn btn-ghost" onClick={() => notify('Showing the two reference runs from README.md.')}>
            <Icon name="calendar" size={14} />
            Reference runs
          </button>
          <button className="btn btn-primary" onClick={() => setView('experiments')}>
            <Icon name="plus" size={14} strokeWidth={2.4} />
            New experiment
          </button>
        </div>
      </div>

      <div className="notice reveal">
        <Icon name="help" size={14} />
        <span>
          <strong>Interface demo.</strong> Numbers are transcribed from the repository README; curves and
          telemetry are illustrative. No Python process is connected.
        </span>
        <button onClick={() => setView('guide')}>
          About the project <Icon name="arrow" size={12} />
        </button>
      </div>

      {/* ---------- metrics ---------- */}
      <div className="metric-grid">
        {highlights.map((h, i) => (
          <MetricCard key={h.label} item={h} index={i} />
        ))}
      </div>

      {/* ---------- chart + side rail ---------- */}
      <div className="grid-2">
        <article className="panel chart-card reveal">
          <div className="card-head">
            <div>
              <h2>
                Training dynamics
                <span className="card-kicker">optimization progress across the run</span>
              </h2>
            </div>
            <div className="card-tools">
              <div className="segmented" role="tablist" aria-label="Metric">
                <button
                  className={mode === 'loss' ? 'on' : ''}
                  onClick={() => setMode('loss')}
                  role="tab"
                  aria-selected={mode === 'loss'}
                >
                  Loss
                </button>
                <button
                  className={mode === 'accuracy' ? 'on' : ''}
                  onClick={() => setMode('accuracy')}
                  role="tab"
                  aria-selected={mode === 'accuracy'}
                >
                  Accuracy
                </button>
                <span className={`seg-thumb ${mode}`} aria-hidden="true" />
              </div>
              <select className="select" value={run} onChange={(e) => setRun(e.target.value)} aria-label="Run">
                <option value="ddp">DDP + AMP</option>
                <option value="baseline">Baseline</option>
              </select>
            </div>
          </div>

          <div className="chart-meta">
            <span className="legend">
              <span>
                <i style={{ background: '#d6f36a' }} />
                Training
              </span>
              <span>
                <i style={{ background: '#a99cff' }} />
                Validation
              </span>
              <span>
                <i className="dash" />
                Other run
              </span>
            </span>
            <span className="chart-unit">{mode === 'loss' ? 'Cross-entropy loss' : 'Top-1 accuracy'}</span>
            <span className="chip tone-muted">Illustrative curves</span>
          </div>

          <TrainingChart mode={mode} run={run} ticks={chartTicks[mode]} compare={compare} />

          <div className="chart-foot">
            <div className="chart-kpi">
              <small>final val {mode === 'loss' ? 'loss' : 'acc'}</small>
              <b className="mono">
                {mode === 'loss'
                  ? compare.loss[run].val.at(-1).toFixed(3)
                  : `${(compare.accuracy[run].val.at(-1) * 100).toFixed(1)}%`}
              </b>
            </div>
            <div className="chart-kpi">
              <small>best train</small>
              <b className="mono">
                {mode === 'loss'
                  ? Math.min(...compare.loss[run].train).toFixed(3)
                  : `${(Math.max(...compare.accuracy[run].train) * 100).toFixed(1)}%`}
              </b>
            </div>
            <div className="chart-kpi">
              <small>generalization gap</small>
              <b className="mono">
                {mode === 'loss'
                  ? (compare.loss[run].val.at(-1) - compare.loss[run].train.at(-1)).toFixed(3)
                  : `${(
                      (Math.max(...compare.accuracy[run].train) - compare.accuracy[run].val.at(-1)) *
                      100
                    ).toFixed(1)}pp`}
              </b>
            </div>
            <div className="chart-kpi grow">
              <small>runtime sketch</small>
              <Pipeline />
            </div>
          </div>
        </article>

        <div className="rail">
          <article className="panel run-overview spot reveal">
            <div className="run-head">
              <span className="run-dot" />
              <div>
                <h3>{best.name}</h3>
                <small className="mono">{best.note}</small>
              </div>
            </div>
            <div className="run-actions">
              <button className="btn btn-lime btn-sm" onClick={() => notify('Launch is disabled in the demo build.')}>
                <Icon name="play" size={12} /> Resume
              </button>
              <button className="btn btn-ghost btn-sm" onClick={() => setView('experiments')}>
                Details
              </button>
            </div>

            <div className="run-progress">
              <div className="run-progress-top">
                <span>Epoch 3 / 3</span>
                <b className="mono">100%</b>
              </div>
              <div className="progress-track">
                <motion.i
                  initial={{ width: 0 }}
                  animate={{ width: '100%' }}
                  transition={{ duration: 1.6, ease: [0.22, 1, 0.36, 1], delay: 0.2 }}
                />
              </div>
              <div className="run-stats">
                <div>
                  <small>accuracy</small>
                  <b className="mono">89.21%</b>
                </div>
                <div>
                  <small>duration</small>
                  <b className="mono">30.82s</b>
                </div>
                <div>
                  <small>procs</small>
                  <b className="mono">02</b>
                </div>
              </div>
            </div>
          </article>

          <article className="panel gauge-card spot reveal">
            <div className="card-head">
              <h2>
                Precision mix
                <span className="card-kicker">autocast + GradScaler</span>
              </h2>
              <span className="chip tone-green">healthy</span>
            </div>
            <div className="gauge-row">
              <Gauge value={82} label="fp16" sub="compute" color="#d6f36a" />
              <Gauge value={18} label="fp32" sub="master wts" color="#a99cff" />
            </div>
            <div className="kv-list">
              <div>
                <span>GradScaler scale</span>
                <b className="mono">65536</b>
              </div>
              <div>
                <span>SyncBatchNorm</span>
                <b className="mono ok">on</b>
              </div>
              <div>
                <span>Sampler epoch</span>
                <b className="mono">3</b>
              </div>
            </div>
          </article>

          <article className="panel tip-card spot reveal">
            <span className="tip-ico">
              <Icon name="zap" size={16} />
            </span>
            <div>
              <h3>Small model, big overhead</h3>
              <p>
                On a CNN this small, all-reduce can cost more than it saves. The DDP run is 8.1s slower than
                the baseline at 2× batch size.
              </p>
              <button onClick={() => setView('guide')} className="link">
                Why <Icon name="arrow" size={12} />
              </button>
            </div>
          </article>
        </div>
      </div>
    </div>
  )
}
