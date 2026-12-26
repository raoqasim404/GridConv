# GridConv: Distributed Training & Heuristic Optimization

GridConv is a high-performance PyTorch demonstration exploring single-node multi-GPU training mechanics (`DistributedDataParallel` + Automatic Mixed Precision) alongside heuristic configuration search strategies (Hill Climbing and Genetic Algorithms).

---

## What's Inside

1. **Baseline (`origin_main.py`)**: Standard single-GPU PyTorch training loop over MNIST using FP32 precision. Serves as our performance and convergence baseline.
2. **Distributed Training (`ddp_main.py` / `ddp_main_torchrun.py`)**: Multi-GPU training pipeline utilizing NCCL backend, `torch.cuda.amp.GradScaler` for mixed-precision stability, `SyncBatchNorm`, and distributed data samplers.
3. **AI Search Extension (`ai_optimizer.py`)**: A standalone heuristic engine exploring 16 training hyperparameters states using Hill Climbing, Genetic Algorithms, and Exhaustive Search.
4. **Interactive Dashboard (`frontend/`)**: React + Vite visualization interface for monitoring training configs and metrics.
5. **Viva & Documentation (`deliverables/`)**: 19-slide animated presentation and Roman Urdu viva guide.

---

## Quick Tour & Usage

Run the heuristic optimization search:

```bash
python ai_optimizer.py --algorithm hill
python ai_optimizer.py --algorithm ga
python ai_optimizer.py --algorithm exhaustive
```

Execute multi-GPU distributed training using `torchrun`:

```bash
torchrun --standalone --nproc_per_node=2 ddp_main_torchrun.py --gpu 0,1
```

Run test suite:

```bash
python -m unittest -v
```

---

## Core Technical Notes

### Why DDP + AMP?
Scaling batch size across multiple GPUs without synchronization bottlenecks requires NCCL process groups. Automatic Mixed Precision (`torch.cuda.amp`) cuts memory overhead in half while maintaining convergence accuracy by leveraging FP16/BF16 tensor cores with dynamic gradient scaling.

### Heuristic Optimizer Proxy
The optimizer module in `ai_optimizer.py` uses a synthetic objective proxy to demonstrate hyperparameter exploration efficiency across discrete configuration states. For production training runs, substitute measured hardware telemetry (throughput, FLOP utilization, loss curve slope).

---

## Author

**Rao Qasim** (`raoqasim404@gmail.com`)
