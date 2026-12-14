import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import Icon from '../components/Icon.jsx'
import { guideSections } from '../data.js'
import { useReveal } from '../hooks.js'

export default function Guide() {
  const reveal = useReveal()
  const [active, setActive] = useState(guideSections[0].id)

  useEffect(() => {
    const blocks = guideSections.map((s) => document.getElementById(`g-${s.id}`)).filter(Boolean)
    const io = new IntersectionObserver(
      (entries) => {
        const vis = entries
          .filter((e) => e.isIntersecting)
          .sort((a, b) => b.intersectionRatio - a.intersectionRatio)[0]
        if (vis) setActive(vis.target.id.replace('g-', ''))
      },
      { rootMargin: '-15% 0px -60% 0px', threshold: [0.15, 0.5, 0.85] }
    )
    blocks.forEach((b) => io.observe(b))
    return () => io.disconnect()
  }, [])

  return (
    <div className="view" ref={reveal}>
      <div className="page-head">
        <div>
          <div className="eyebrow">
            <i />
            Project guide
          </div>
          <h1>
            Distributed training, <span className="grad-text">explained</span>
          </h1>
          <p className="page-sub">A visual companion to the repository's PyTorch DDP + AMP examples.</p>
        </div>
        <a
          className="btn btn-ghost"
          href="https://github.com/raoqasim404/GridConv"
          target="_blank"
          rel="noopener noreferrer"
        >
          <Icon name="github" size={14} />
          Open GitHub repo
          <Icon name="external" size={13} />
        </a>
      </div>

      <div className="docs">
        <aside className="docs-toc">
          <b>On this page</b>
          {guideSections.map((s) => (
            <a
              key={s.id}
              href={`#g-${s.id}`}
              className={active === s.id ? 'on' : ''}
              onClick={(e) => {
                e.preventDefault()
                document.getElementById(`g-${s.id}`)?.scrollIntoView({ behavior: 'smooth', block: 'center' })
              }}
            >
              {s.title}
            </a>
          ))}
          <div className="toc-cta">
            <Icon name="sparkles" size={13} />
            <span>Every snippet is lifted from the repo, not paraphrased.</span>
          </div>
        </aside>

        <article className="docs-body">
          {guideSections.map((s, i) => (
            <motion.section
              key={s.id}
              id={`g-${s.id}`}
              className="panel doc-block spot reveal"
              initial={{ opacity: 0, y: 18 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: '-60px' }}
              transition={{ duration: 0.6, delay: i * 0.04, ease: [0.22, 1, 0.36, 1] }}
            >
              <div className="doc-num mono">{String(i + 1).padStart(2, '0')}</div>
              <div className="doc-inner">
                <h2>{s.title}</h2>
                {s.body.map((p, k) => (
                  <p key={k}>{p}</p>
                ))}
                {s.list && (
                  <ul className="doc-list">
                    {s.list.map((li, k) => (
                      <li key={k}>
                        <Icon name="check" size={13} />
                        {li}
                      </li>
                    ))}
                  </ul>
                )}
                {s.code && (
                  <pre className="code">
                    {s.code.split('\n').map((line, k) => (
                      <span key={k} className={line.trim().startsWith('#') ? 'code-comment' : ''}>
                        {line}
                        {'\n'}
                      </span>
                    ))}
                  </pre>
                )}
              </div>
            </motion.section>
          ))}

          <div className="doc-cta panel">
            <div>
              <h3>Run it yourself</h3>
              <p>The DDP example needs two visible CUDA devices and a PyTorch build with NCCL.</p>
            </div>
            <a
              className="btn btn-lime"
              href="https://github.com/raoqasim404/GridConv"
              target="_blank"
              rel="noopener noreferrer"
            >
              <Icon name="github" size={14} /> View source
            </a>
          </div>
        </article>
      </div>
    </div>
  )
}
