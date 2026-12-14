import { useMemo, useState, useRef, useEffect } from 'react'

/* ---------------- Sparkline (pure SVG) ---------------- */
export function Sparkline({ values, color = '#a99cff', width = 62, height = 22 }) {
  const { line, area } = useMemo(() => {
    const min = Math.min(...values)
    const max = Math.max(...values)
    const span = max - min || 1
    const pts = values.map((v, i) => [
      (i / (values.length - 1)) * width,
      height - 2 - ((v - min) / span) * (height - 5),
    ])
    const d = pts.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(2)} ${p[1].toFixed(2)}`).join(' ')
    return { line: d, area: `${d} L${width} ${height} L0 ${height} Z` }
  }, [values, width, height])
  const id = useMemo(() => `sp-${Math.random().toString(36).slice(2, 8)}`, [])
  return (
    <svg className="spark" width={width} height={height} viewBox={`0 0 ${width} ${height}`} aria-hidden="true">
      <defs>
        <linearGradient id={id} x1="0" x2="0" y1="0" y2="1">
          <stop offset="0" stopColor={color} stopOpacity="0.34" />
          <stop offset="1" stopColor={color} stopOpacity="0" />
        </linearGradient>
      </defs>
      <path d={area} fill={`url(#${id})`} />
      <path d={line} fill="none" stroke={color} strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  )
}

/* ---------------- Training curve chart ---------------- */
const W = 820
const H = 300
const PAD = { l: 46, r: 16, t: 18, b: 34 }

function buildPath(values, max, w, h) {
  const n = values.length
  const pts = values.map((v, i) => [(i / (n - 1)) * w, h - (v / max) * h])
  let d = ''
  pts.forEach((p, i) => {
    if (!i) {
      d += `M${p[0].toFixed(2)} ${p[1].toFixed(2)}`
      return
    }
    const prev = pts[i - 1]
    const cx = (prev[0] + p[0]) / 2
    d += ` C${cx.toFixed(2)} ${prev[1].toFixed(2)}, ${cx.toFixed(2)} ${p[1].toFixed(2)}, ${p[0].toFixed(
      2
    )} ${p[1].toFixed(2)}`
  })
  return { d, pts }
}

export function TrainingChart({ mode, run, ticks, compare }) {
  const [hover, setHover] = useState(null)
  const svgRef = useRef(null)
  const data = compare[mode][run]
  const max = mode === 'loss' ? 2 : 1
  const iw = W - PAD.l - PAD.r
  const ih = H - PAD.t - PAD.b

  const train = useMemo(() => buildPath(data.train, max, iw, ih), [data, max, iw, ih])
  const val = useMemo(() => buildPath(data.val, max, iw, ih), [data, max, iw, ih])
  const alt = useMemo(() => compare[mode][run === 'ddp' ? 'baseline' : 'ddp'], [compare, mode, run])
  const altVal = useMemo(() => buildPath(alt.val, max, iw, ih), [alt, max, iw, ih])

  const onMove = (e) => {
    const r = svgRef.current.getBoundingClientRect()
    const x = ((e.clientX - r.left) / r.width) * W
    const t = Math.min(1, Math.max(0, (x - PAD.l) / iw))
    setHover(t)
  }

  const idx = hover == null ? null : Math.round(hover * (data.train.length - 1))
  const px = idx == null ? 0 : (idx / (data.train.length - 1)) * iw
  const fmt = (v) => (mode === 'loss' ? v.toFixed(3) : `${(v * 100).toFixed(1)}%`)

  return (
    <div className="chart" onPointerMove={onMove} onPointerLeave={() => setHover(null)}>
      <svg ref={svgRef} viewBox={`0 0 ${W} ${H}`} className="chart-svg" role="img" aria-label="Training curves">
        <defs>
          <linearGradient id="fill-train" x1="0" x2="0" y1="0" y2="1">
            <stop offset="0" stopColor={mode === 'loss' ? '#d6f36a' : '#a99cff'} stopOpacity="0.26" />
            <stop offset="1" stopColor={mode === 'loss' ? '#d6f36a' : '#a99cff'} stopOpacity="0" />
          </linearGradient>
          <linearGradient id="line-train" x1="0" x2="1" y1="0" y2="0">
            <stop offset="0" stopColor="#e9ff9b" />
            <stop offset="0.55" stopColor="#d6f36a" />
            <stop offset="1" stopColor="#a99cff" />
          </linearGradient>
          <filter id="glow-line" x="-20%" y="-40%" width="140%" height="180%">
            <feGaussianBlur stdDeviation="3.4" result="b" />
            <feMerge>
              <feMergeNode in="b" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
          <clipPath id="plot">
            <rect x="0" y="0" width={iw} height={ih} />
          </clipPath>
        </defs>

        <g transform={`translate(${PAD.l},${PAD.t})`}>
          {/* horizontal grid + y labels */}
          {[0, 1, 2, 3, 4].map((i) => {
            const y = (ih / 4) * i
            return (
              <g key={i}>
                <line x1="0" y1={y} x2={iw} y2={y} className="g-line" />
                <text x="-10" y={y + 3.5} className="g-label" textAnchor="end">
                  {ticks[4 - i]}
                </text>
              </g>
            )
          })}
          {/* x labels = epochs */}
          {[0, 1, 2, 3].map((i) => {
            const x = (iw / 3) * i
            return (
              <g key={i}>
                <line x1={x} y1={ih} x2={x} y2={ih + 4} className="g-tick" />
                <text x={x} y={ih + 20} className="g-label" textAnchor="middle">
                  {i === 3 ? 'epoch 3' : `e${i + 1}`}
                </text>
              </g>
            )
          })}

          <g clipPath="url(#plot)">
            {/* comparison curve */}
            <path d={altVal.d} className="curve compare" />
            {/* validation */}
            <path d={val.d} className="curve val" />
            {/* training area + line */}
            <path d={`${train.d} L${iw} ${ih} L0 ${ih} Z`} fill="url(#fill-train)" className="curve-area" />
            <path
              d={train.d}
              className="curve train"
              stroke="url(#line-train)"
              filter="url(#glow-line)"
            />
          </g>

          {idx != null && (
            <g className="cursor">
              <line x1={px} y1="0" x2={px} y2={ih} className="g-cursor" />
              <circle r="4.5" cx={px} cy={ih - (data.train[idx] / max) * ih} className="dot train-dot" />
              <circle r="3.6" cx={px} cy={ih - (data.val[idx] / max) * ih} className="dot val-dot" />
            </g>
          )}
        </g>
      </svg>

      {idx != null && (
        <div
          className="chart-tip"
          style={{ left: `${((PAD.l + px) / W) * 100}%` }}
        >
          <span className="mono tip-epoch">step {idx + 1}</span>
          <span className="tip-row">
            <i style={{ background: '#d6f36a' }} /> train <b className="mono">{fmt(data.train[idx])}</b>
          </span>
          <span className="tip-row">
            <i style={{ background: '#a99cff' }} /> val <b className="mono">{fmt(data.val[idx])}</b>
          </span>
          <span className="tip-row dim">
            <i style={{ background: '#5f6579' }} /> {run === 'ddp' ? 'baseline' : 'ddp'} val{' '}
            <b className="mono">{fmt(alt.val[Math.min(idx, alt.val.length - 1)])}</b>
          </span>
        </div>
      )}
    </div>
  )
}

/* ---------------- Radial gauge ---------------- */
export function Gauge({ value, max = 100, label, sub, color = '#d6f36a', size = 132 }) {
  const [p, setP] = useState(0)
  useEffect(() => {
    const t = setTimeout(() => setP(value / max), 220)
    return () => clearTimeout(t)
  }, [value, max])
  const r = 52
  const c = 2 * Math.PI * r
  return (
    <div className="gauge" style={{ width: size }}>
      <svg viewBox="0 0 132 132">
        <circle cx="66" cy="66" r={r} className="gauge-track" />
        <circle
          cx="66"
          cy="66"
          r={r}
          className="gauge-arc"
          stroke={color}
          strokeDasharray={c}
          strokeDashoffset={c - c * p}
          transform="rotate(-90 66 66)"
        />
        <circle cx="66" cy="66" r={r - 9} className="gauge-inner" />
      </svg>
      <div className="gauge-copy">
        <b className="mono">{label}</b>
        <small>{sub}</small>
      </div>
    </div>
  )
}
