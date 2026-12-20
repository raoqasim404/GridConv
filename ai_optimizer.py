"""Course-aligned search extension for choosing a GridConv training configuration.

The default objective is an explicitly synthetic proxy. Replace proxy_score with
measured end-to-end epoch times before making performance claims.
"""
from __future__ import annotations
import argparse
import random
from dataclasses import dataclass

BATCHES = (16, 32, 64, 128)
WORKERS = (0, 2, 4, 8)
CONFIGS = tuple((b, w) for b in BATCHES for w in WORKERS)

@dataclass(frozen=True)
class Result:
    config: tuple[int, int]
    score: float
    evaluations: int


def proxy_score(config: tuple[int, int]) -> float:
    """Synthetic lower-is-better score; not actual GridConv runtime."""
    batch, workers = config
    # A transparent toy cost model with a smooth optimum and overhead penalties.
    return (100.0 / batch) + (batch / 45.0) + abs(workers - 4) * 0.8 + workers * 0.12


def neighbors(config: tuple[int, int]) -> list[tuple[int, int]]:
    b, w = config
    opts = []
    for candidate in CONFIGS:
        cb, cw = candidate
        if (cb != b and cw == w) or (cb == b and cw != w):
            opts.append(candidate)
    return opts


def hill_climb(start=(32, 2), max_steps=50, score_fn=proxy_score) -> Result:
    """Steepest-descent local search; may stop at a local optimum."""
    current = start
    calls = 1
    for _ in range(max_steps):
        nxt = min(neighbors(current), key=score_fn)
        calls += len(neighbors(current))
        if score_fn(nxt) >= score_fn(current):
            break
        current = nxt
    return Result(current, score_fn(current), calls)


def genetic_search(population_size=8, generations=12, seed=7, score_fn=proxy_score) -> Result:
    """Small genetic algorithm over (batch, workers), minimizing score."""
    rng = random.Random(seed)
    population = rng.sample(list(CONFIGS), min(population_size, len(CONFIGS)))
    calls = len(population)
    for _ in range(generations):
        population.sort(key=score_fn)
        elite = population[:max(2, len(population)//2)]
        children = elite[:]
        while len(children) < population_size:
            p1, p2 = rng.choice(elite), rng.choice(elite)
            child = (p1[0] if rng.random() < .5 else p2[0], p1[1] if rng.random() < .5 else p2[1])
            if rng.random() < .2:
                child = rng.choice(CONFIGS)
            children.append(child)
        population = children[:population_size]
        calls += len(population)
    best = min(population, key=score_fn)
    return Result(best, score_fn(best), calls)


def exhaustive_search(score_fn=proxy_score) -> Result:
    best = min(CONFIGS, key=score_fn)
    return Result(best, score_fn(best), len(CONFIGS))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--algorithm', choices=['hill', 'ga', 'exhaustive'], default='hill')
    args = parser.parse_args()
    result = {'hill': hill_climb, 'ga': genetic_search, 'exhaustive': exhaustive_search}[args.algorithm]()
    print(f'algorithm={args.algorithm} config(batch_size={result.config[0]}, workers={result.config[1]})')
    print(f'synthetic_proxy_score={result.score:.3f} evaluations={result.evaluations}')
    print('NOTE: synthetic proxy only; measure real epoch times before claiming speedups.')

if __name__ == '__main__':
    main()
