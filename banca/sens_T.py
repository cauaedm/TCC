"""Banca 2026-12-08 (B-033, linha T): sensibilidade aos meses de caixa por rodada (T = 12, 18, 24).
Diferença pareada por semente contra T = 18. Poucas sementes: é triagem, não resultado.
Uso: python -m banca.sens_T [--seeds 4]"""
import argparse
import os
from multiprocessing import Pool

import numpy as np

from modelo.axtell_vc import simulate_vc, summarize

KEYS = ["tvpi", "dpi", "output", "scaleups", "refused", "down_rounds"]


def run(job):
    T, s = job
    m = summarize(*simulate_vc(seed=s, T=T))
    return T, s, [m[k] for k in KEYS]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=4)
    n = ap.parse_args().seeds
    with Pool(os.cpu_count()) as p:
        R = {(T, s): v for T, s, v in p.map(run, [(T, s) for T in (12, 18, 24) for s in range(1, n + 1)])}
    ref = np.array([R[(18, s)] for s in range(1, n + 1)], float)
    print("T=18 (ref.)  " + "  ".join(f"{k}={v:.3g}" for k, v in zip(KEYS, ref.mean(0))))
    for T in (12, 24):
        d = np.array([R[(T, s)] for s in range(1, n + 1)], float) - ref
        t = d.mean(0) / (d.std(0, ddof=1) / np.sqrt(n))
        print(f"T={T} - T=18  " + "  ".join(f"{k}={a:+.3g} ({b:+.1f})" for k, a, b in zip(KEYS, d.mean(0), t)))
