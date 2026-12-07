"""Benchmark four data layouts. Writes results.csv and results.png."""
import csv
import gc
import time
import tracemalloc

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from layouts import LAYOUTS, make_data

SIZES = [10_000, 100_000, 500_000]
STEPS = 5
DT = 0.01


def best_time(fn, repeats=5):
    best = float("inf")
    for _ in range(repeats):
        t = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t)
    return best


def main():
    rows = []
    for n in SIZES:
        xs, vs = make_data(n)
        for name, (build, step, total) in LAYOUTS.items():
            gc.collect()
            tracemalloc.start()
            data = build(xs, vs)
            mem = tracemalloc.get_traced_memory()[0] / 1024 / 1024
            tracemalloc.stop()
            t_step = best_time(lambda: [step(data, DT) for _ in range(STEPS)])
            t_sum = best_time(lambda: total(data))
            rows.append((n, name, t_step * 1000 / STEPS, t_sum * 1000, mem))
            print(f"n={n:7} {name:16} step={t_step*1000/STEPS:9.2f} ms "
                  f"sum={t_sum*1000:8.2f} ms mem={mem:7.2f} MiB")
    with open("results.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["n", "layout", "step_ms", "sum_ms", "mem_mib"])
        w.writerows(rows)

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for ax, col, title in ((axes[0], 2, "Update step (ms, log scale)"),
                           (axes[1], 3, "Sum pass (ms, log scale)")):
        for name in LAYOUTS:
            pts = [(r[0], r[col]) for r in rows if r[1] == name]
            ax.plot(*zip(*pts), marker="o", label=name)
        ax.set_xscale("log"); ax.set_yscale("log")
        ax.set_xlabel("Number of particles"); ax.set_title(title)
        ax.grid(alpha=0.3)
    axes[0].legend()
    plt.tight_layout()
    plt.savefig("results.png", dpi=200)


if __name__ == "__main__":
    main()
