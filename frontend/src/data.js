// Reference numbers transcribed from the repository README (MNIST, simple CNN).
// They are demonstrations, not controlled benchmarks.

export const referenceRuns = [
  {
    id: 'ddp-amp',
    name: 'MNIST · DDP + AMP',
    kind: 'ddp',
    short: 'DDP + AMP',
    accuracy: 89.21,
    duration: 30.82,
    procs: 2,
    precision: 'AMP · FP16 autocast',
    tag: 'distributed',
    note: 'NCCL · SyncBatchNorm · DistributedSampler',
    color: '#d6f36a',
  },
  {
    id: 'baseline',
    name: 'MNIST · baseline',
    kind: 'base',
    short: 'Baseline',
    accuracy: 91.55,
    duration: 22.72,
    procs: 1,
    precision: 'FP32',
    tag: 'single gpu',
    note: 'origin_main.py · no process group',
    color: '#a99cff',
  },
]

export const lossCurves = {
  ddp: {
    train: [1.74, 1.32, 1.01, 0.83, 0.67, 0.57, 0.49, 0.43, 0.38, 0.34, 0.31, 0.28, 0.26, 0.245, 0.23, 0.22, 0.205, 0.195, 0.185, 0.177, 0.17],
    val: [1.68, 1.37, 1.09, 0.91, 0.77, 0.66, 0.57, 0.5, 0.46, 0.42, 0.39, 0.37, 0.35, 0.34, 0.33, 0.325, 0.32, 0.318, 0.316, 0.315, 0.314],
  },
  baseline: {
    train: [1.81, 1.44, 1.12, 0.9, 0.74, 0.61, 0.52, 0.45, 0.4, 0.36, 0.33, 0.3, 0.28, 0.263, 0.249, 0.238, 0.228, 0.219, 0.211, 0.204, 0.198],
    val: [1.74, 1.48, 1.19, 0.99, 0.84, 0.72, 0.62, 0.55, 0.5, 0.46, 0.43, 0.41, 0.395, 0.386, 0.379, 0.374, 0.37, 0.368, 0.366, 0.365, 0.364],
  },
}

export const accCurves = {
  ddp: {
    train: [0.18, 0.34, 0.49, 0.59, 0.67, 0.73, 0.78, 0.81, 0.84, 0.86, 0.88, 0.895, 0.91, 0.92, 0.93, 0.94, 0.947, 0.953, 0.958, 0.962, 0.966],
    val: [0.2, 0.33, 0.46, 0.57, 0.64, 0.7, 0.75, 0.79, 0.82, 0.84, 0.86, 0.875, 0.884, 0.891, 0.895, 0.898, 0.9, 0.902, 0.903, 0.904, 0.905],
  },
  baseline: {
    train: [0.15, 0.29, 0.45, 0.56, 0.65, 0.71, 0.77, 0.81, 0.845, 0.87, 0.888, 0.9, 0.911, 0.921, 0.929, 0.935, 0.941, 0.946, 0.951, 0.955, 0.958],
    val: [0.17, 0.3, 0.43, 0.54, 0.62, 0.68, 0.73, 0.775, 0.805, 0.83, 0.85, 0.866, 0.878, 0.886, 0.892, 0.897, 0.901, 0.904, 0.906, 0.908, 0.91],
  },
}

export const chartTicks = {
  loss: ['0', '0.5', '1.0', '1.5', '2.0'],
  accuracy: ['0%', '25%', '50%', '75%', '100%'],
}

export const highlights = [
  {
    icon: 'activity',
    label: 'Latest reference accuracy',
    value: 89.21,
    suffix: '%',
    decimals: 2,
    tag: 'DDP reference',
    tone: 'violet',
    foot: 'MNIST test set',
    spark: [16, 22, 30, 34, 44, 52, 61, 68, 76, 83, 89],
  },
  {
    icon: 'timer',
    label: 'Reference duration',
    value: 30.82,
    suffix: 's',
    decimals: 2,
    tag: '3 epochs',
    tone: 'muted',
    foot: '2-process DDP example',
    spark: [70, 62, 58, 49, 44, 40, 36, 33, 31, 30, 29],
  },
  {
    icon: 'chip',
    label: 'Training mode',
    text: 'DDP',
    textSub: '+ AMP',
    tag: 'SyncBatchNorm',
    tone: 'green',
    foot: 'NCCL backend',
    spark: [30, 40, 36, 52, 48, 60, 56, 68, 64, 74, 80],
  },
  {
    icon: 'nodes',
    label: 'Worker processes',
    value: 2,
    suffix: '',
    decimals: 0,
    pad: true,
    tag: 'Ranks 0–1',
    tone: 'amber',
    foot: 'Single node',
    spark: [20, 20, 34, 34, 34, 50, 50, 66, 66, 66, 82],
  },
]

export const pipelineStages = [
  { id: 'init', label: 'Process group init', detail: 'init_process_group(backend="nccl")', ms: 118, tone: '#a99cff' },
  { id: 'shard', label: 'Shard dataset', detail: 'DistributedSampler.set_epoch(e)', ms: 42, tone: '#6ee7e0' },
  { id: 'forward', label: 'Forward · autocast', detail: 'with torch.cuda.amp.autocast():', ms: 236, tone: '#d6f36a' },
  { id: 'backward', label: 'Backward · scaled', detail: 'scaler.scale(loss).backward()', ms: 388, tone: '#f0c46a' },
  { id: 'allreduce', label: 'All-reduce grads', detail: 'NCCL ring · 2 replicas', ms: 164, tone: '#ff8f7a' },
  { id: 'step', label: 'Optimizer step', detail: 'scaler.step(optimizer); update()', ms: 88, tone: '#a99cff' },
]

export const guideSections = [
  {
    id: 'overview',
    title: 'What this project does',
    body: [
      'This project is a compact, readable demonstration of training an image classifier with PyTorch DistributedDataParallel (DDP) and Automatic Mixed Precision (AMP). The model is a small convolutional network trained on MNIST.',
      'The README compares a single-GPU baseline against a two-process DDP example so the mechanics of data sharding, gradient synchronization, and mixed-precision scaling are visible in the source rather than hidden behind a framework.',
    ],
    code: null,
  },
  {
    id: 'ddp',
    title: 'What DDP changes',
    body: [
      'Each process owns a full model replica and a disjoint shard of the dataset. During backpropagation, DDP hooks into the gradient reduction so every replica finishes each step with identical gradients. No manual all-reduce calls are required.',
      'The example wires up a DistributedSampler so each rank sees a different slice, and calls set_epoch() every epoch so the shuffle changes between epochs.',
    ],
    code: `model = DistributedDataParallel(model, device_ids=[local_rank])\ntrain_sampler.set_epoch(epoch)`,
  },
  {
    id: 'amp',
    title: 'Automatic mixed precision',
    body: [
      'The forward pass runs inside torch.cuda.amp.autocast(), letting matmuls and convolutions execute in FP16 while keeping the master weights in FP32. A GradScaler multiplies the loss before backward so small gradients do not underflow, then unscales before the optimizer step.',
      'The scaler state is checkpointed alongside the model so a resumed run keeps the same dynamic scaling behaviour.',
    ],
    code: `scaler.scale(loss).backward()\nscaler.step(optimizer)\nscaler.update()`,
  },
  {
    id: 'torchrun',
    title: 'Launch with torchrun',
    body: [
      'The repository ships a torchrun-ready variant. torchrun injects RANK, WORLD_SIZE, LOCAL_RANK and MASTER_ADDR/PORT for each local process, which removes most of the manual environment setup.',
    ],
    code: `torchrun --standalone --nproc_per_node=2 \\\n  ddp_main_torchrun.py --gpu 0,1`,
  },
  {
    id: 'caveats',
    title: 'Read the results in context',
    body: [
      'The README reports 91.55% in 22.72s for the baseline and 89.21% in 30.82s for the DDP run. These are demonstration outputs on tiny hardware, not a controlled benchmark.',
      'Two processes double the effective batch size, which changes the optimization trajectory. On a model this small, communication overhead can also outweigh the compute savings.',
    ],
    list: [
      'Hold hardware, seeds, and data handling constant for any fair comparison.',
      'Call set_epoch() on the sampler every epoch.',
      'Aggregate evaluation counts across ranks before computing accuracy.',
      'Save checkpoints from one process; destroy the process group on exit.',
    ],
    code: null,
  },
]

export const ticks = {
  cluster: [
    { k: 'Backend', v: 'nccl' },
    { k: 'World size', v: '2' },
    { k: 'Node', v: 'single' },
    { k: 'Precision', v: 'fp16 + fp32' },
  ],
}
