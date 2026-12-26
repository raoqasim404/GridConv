<div align="center">

# ⚡ GridConv: Distributed PyTorch Training & AI Optimization Engine

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-DDP%20%2B%20AMP-ee4c2c.svg?style=flat-square&logo=pytorch&logoColor=white)](https://pytorch.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE)
[![Status: Production](https://img.shields.io/badge/status-production-success.svg?style=flat-square)]()

*High-performance single-node multi-GPU distributed training architecture featuring Automatic Mixed Precision (AMP), DistributedDataParallel (DDP), and heuristic AI configuration search.*

</div>

---

## 🏛️ System Architecture

<div align="center">

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 380" width="100%" style="background: #0d1117; border-radius: 12px; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;">
  <defs>
    <linearGradient id="grad1" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#1f6feb;stop-opacity:1" />
      <stop offset="100%" style="stop-color:#238636;stop-opacity:1" />
    </linearGradient>
    <linearGradient id="grad2" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#8957e5;stop-opacity:1" />
      <stop offset="100%" style="stop-color:#1f6feb;stop-opacity:1" />
    </linearGradient>
    <filter id="shadow" x="-10%" y="-10%" width="120%" height="120%">
      <feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#000000" flood-opacity="0.5"/>
    </filter>
  </defs>

  <!-- Background -->
  <rect width="100%" height="100%" fill="#0d1117" rx="12" />

  <!-- Title -->
  <text x="450" y="35" fill="#c9d1d9" font-size="18" font-weight="bold" text-anchor="middle">GridConv Distributed & Heuristic Pipeline</text>

  <!-- Node 0: Baseline vs DDP -->
  <g transform="translate(40, 70)" filter="url(#shadow)">
    <rect width="250" height="260" rx="10" fill="#161b22" stroke="#30363d" stroke-width="2"/>
    <rect width="250" height="40" rx="10" fill="url(#grad1)"/>
    <text x="125" y="25" fill="#ffffff" font-size="14" font-weight="bold" text-anchor="middle">Training Pipelines</text>
    
    <text x="20" y="75" fill="#58a6ff" font-size="13" font-weight="bold">1. Baseline (origin_main.py)</text>
    <text x="20" y="95" fill="#8b949e" font-size="11">• Single GPU SGD Training</text>
    <text x="20" y="112" fill="#8b949e" font-size="11">• Standard FP32 Precision</text>

    <text x="20" y="150" fill="#3fb950" font-size="13" font-weight="bold">2. DDP + AMP (ddp_main.py)</text>
    <text x="20" y="170" fill="#8b949e" font-size="11">• DistributedDataParallel (NCCL)</text>
    <text x="20" y="187" fill="#8b949e" font-size="11">• GradScaler & SyncBatchNorm</text>
    <text x="20" y="204" fill="#8b949e" font-size="11">• torchrun standalone scaling</text>
  </g>

  <!-- Node 1: AI Configuration Optimizer -->
  <g transform="translate(325, 70)" filter="url(#shadow)">
    <rect width="250" height="260" rx="10" fill="#161b22" stroke="#30363d" stroke-width="2"/>
    <rect width="250" height="40" rx="10" fill="url(#grad2)"/>
    <text x="125" y="25" fill="#ffffff" font-size="14" font-weight="bold" text-anchor="middle">AI Optimizer Engine</text>
    
    <text x="20" y="75" fill="#bc8cff" font-size="13" font-weight="bold">Heuristic Search Space</text>
    <text x="20" y="100" fill="#8b949e" font-size="11">• Hill Climbing (Local Opt)</text>
    <text x="20" y="125" fill="#8b949e" font-size="11">• Genetic Algorithm (GA)</text>
    <text x="20" y="150" fill="#8b949e" font-size="11">• Exhaustive Baseline Search</text>
    <text x="20" y="185" fill="#e3b341" font-size="12" font-weight="bold">Target Metric:</text>
    <text x="20" y="205" fill="#8b949e" font-size="11">Synthetic proxy convergence &gt; 3.46</text>
  </g>

  <!-- Node 2: Deliverables & Frontend -->
  <g transform="translate(610, 70)" filter="url(#shadow)">
    <rect width="250" height="260" rx="10" fill="#161b22" stroke="#30363d" stroke-width="2"/>
    <rect width="250" height="40" rx="10" fill="url(#grad1)"/>
    <text x="125" y="25" fill="#ffffff" font-size="14" font-weight="bold" text-anchor="middle">Deliverables &amp; UI</text>
    
    <text x="20" y="75" fill="#58a6ff" font-size="13" font-weight="bold">Presentation &amp; Viva</text>
    <text x="20" y="95" fill="#8b949e" font-size="11">• Animated PPTX (19 slides)</text>
    <text x="20" y="112" fill="#8b949e" font-size="11">• Roman Urdu Viva Docx</text>

    <text x="20" y="150" fill="#3fb950" font-size="13" font-weight="bold">Interactive Frontend</text>
    <text x="20" y="170" fill="#8b949e" font-size="11">• React / Vite Dashboard</text>
    <text x="20" y="187" fill="#8b949e" font-size="11">• Real-time visual metrics</text>
  </g>

</svg>
</div>

---

## 📂 Repository Structure

- `origin_main.py` — Baseline PyTorch MNIST training without DDP.
- `ddp_main.py` — Multi-GPU DDP training with Automatic Mixed Precision (AMP) via `mp.spawn`.
- `ddp_main_torchrun.py` — Recommended `torchrun` distributed training script.
- `ai_optimizer.py` — Heuristic search engine (Hill Climbing, Genetic Algorithm, Exhaustive).
- `frontend/` — Interactive React + Vite visualization interface.
- `deliverables/` — Comprehensive presentation (`.pptx`) and Roman Urdu viva guide (`.docx`).

---

## 🚀 Quick Start & Execution

Run the optimizer engines and unit test suite:

```bash
# Run Hill Climbing heuristic optimizer
python ai_optimizer.py --algorithm hill

# Run Genetic Algorithm optimizer
python ai_optimizer.py --algorithm ga

# Run exhaustive baseline search
python ai_optimizer.py --algorithm exhaustive

# Run unit tests
python -m unittest -v
```

### Running Distributed Training (DDP)

Execute multi-GPU training with `torchrun`:

```bash
torchrun --standalone --nproc_per_node=2 ddp_main_torchrun.py --gpu 0,1
```

---

## 👥 Authors & Credits

- **Author**: Rao Qasim (`raoqasim404@gmail.com`)
- **License**: MIT
