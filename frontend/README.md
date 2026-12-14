# Parallax — Distributed Training Lab

An interactive, WebGL-powered front end for the **GridConv** PyTorch
`DistributedDataParallel` + `Automatic Mixed Precision` example.

Built with React 18, Vite, three.js / react-three-fiber and Framer Motion.

## What's inside

| View | What it shows |
| --- | --- |
| **Overview** | Hero 3D scene (two GPU replicas exchanging gradient packets over an NCCL ring), animated reference metrics, an interactive training-curve chart with hover inspection, precision gauges and a runtime pipeline sketch. |
| **Experiments** | Live run configurator that composes a real `torchrun` command, filterable reference-run table, and side-by-side comparison cards. |
| **GPU cluster** | A second WebGL scene: a two-slot GPU chassis with spinning fans, per-rank utilisation bars and an animated NVLink bridge. Hovering a rank isolates it in the shard map. |
| **Project guide** | The README's DDP/AMP explanation, scroll-spied table of contents, and the exact code snippets from the repository. |

Every number shown (91.55% / 22.72s baseline, 89.21% / 30.82s DDP) is transcribed
from the repository README. Curves and telemetry are illustrative — no Python
process is connected.

## Develop

```bash
cd frontend
npm install
npm run dev      # http://localhost:5173
npm run build    # -> frontend/dist
```

## Deploy

The repo ships `frontend/vercel.json`. On Vercel set **Root Directory** to
`frontend`; the framework preset is Vite, build `npm run build`, output `dist`.

## Stack

- `three` + `@react-three/fiber` + `@react-three/drei` — instanced GPU slabs, rounded-box replicas, tube geometry for all-reduce arcs, additive-blended point packets, procedural fans and grids.
- `framer-motion` — page transitions, scroll-triggered reveals, animated bars, the sliding nav pill, and the toast.
- Pure-SVG charts — a custom catmull-rom-ish bezier curve renderer with gradient strokes, glow filters and crosshair tooltips.
- No UI kit, no CSS framework: ~1.5k lines of hand-written CSS with a token layer.
