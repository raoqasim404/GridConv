import { motion } from 'framer-motion'
import HeroScene from './HeroScene.jsx'
import Icon from './Icon.jsx'

const ease = [0.22, 1, 0.36, 1]

const stats = [
  { k: '89.21%', v: 'DDP accuracy' },
  { k: '30.82s', v: '3 epochs' },
  { k: '2×', v: 'processes' },
  { k: 'NCCL', v: 'backend' },
]

export default function Hero({ setView }) {
  return (
    <section className="hero" id="overview-hero">
      <div className="hero-bg" aria-hidden="true">
        <HeroScene />
        <div className="hero-grid-fade" />
      </div>

      <div className="hero-inner">
        <motion.div
          className="hero-badge"
          initial={{ opacity: 0, y: 14 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, ease }}
        >
          <span className="live-dot" />
          PyTorch · DistributedDataParallel · AMP
          <span className="badge-sep" />
          <span className="badge-dim">MNIST reference lab</span>
        </motion.div>

        <motion.h1
          className="hero-title"
          initial={{ opacity: 0, y: 26, filter: 'blur(9px)' }}
          animate={{ opacity: 1, y: 0, filter: 'blur(0px)' }}
          transition={{ duration: 1.05, ease, delay: 0.08 }}
        >
          See the gradient
          <br />
          <span className="grad-text">travel.</span>
        </motion.h1>

        <motion.p
          className="hero-sub"
          initial={{ opacity: 0, y: 18 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.95, ease, delay: 0.2 }}
        >
          An interactive 3D lab for the GridConv DDP + AMP example. Watch two replicas sync, shard MNIST,
          and stream a torchrun job — every number traced back to the repository.
        </motion.p>

        <motion.div
          className="hero-cta"
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.9, ease, delay: 0.3 }}
        >
          <button className="btn btn-lime btn-lg" onClick={() => setView('experiments')}>
            <Icon name="play" size={14} strokeWidth={2.2} />
            Open the experiment
          </button>
          <button className="btn btn-ghost btn-lg" onClick={() => setView('guide')}>
            Read the guide
            <Icon name="arrow" size={14} />
          </button>
        </motion.div>

        <motion.div
          className="hero-stats"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 1, delay: 0.42 }}
        >
          {stats.map((s, i) => (
            <motion.div
              key={s.v}
              className="hero-stat"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.7, delay: 0.46 + i * 0.08, ease }}
            >
              <b className="mono">{s.k}</b>
              <span>{s.v}</span>
            </motion.div>
          ))}
        </motion.div>
      </div>

      <motion.div
        className="hero-hint"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 1.1, duration: 1 }}
      >
        <Icon name="cursor" size={13} />
        move your cursor to orbit the cluster
      </motion.div>

      <div className="hero-scroll" aria-hidden="true">
        <span />
      </div>
    </section>
  )
}
