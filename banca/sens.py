"""Banca: sensibilidade a um parâmetro de BASE (generaliza sens_T.py). Diferença pareada por semente
contra o valor de referência. Poucas sementes: é triagem, não resultado.
Uso: python -m banca.sens follow_min 0.25 0.10 0.50 [--seeds 6]   (o primeiro valor é a referência)"""
import argparse
import os
from multiprocessing import Pool

import numpy as np

from modelo.axtell_vc import simulate_vc, summarize

KEYS = ["tvpi", "dpi", "output", "scaleups", "refused", "down_rounds"]


def run(job):
    name, v, s = job
    m = summarize(*simulate_vc(seed=s, **{name: v}))
    return v, s, [m[k] for k in KEYS]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("param")
    ap.add_argument("values", type=float, nargs="+")
    ap.add_argument("--seeds", type=int, default=6)
    a = ap.parse_args()
    seeds = range(1, a.seeds + 1)
    with Pool(os.cpu_count()) as p:
        R = {(v, s): r for v, s, r in p.map(run, [(a.param, v, s) for v in a.values for s in seeds])}
    ref = np.array([R[(a.values[0], s)] for s in seeds], float)
    print(f"{a.param}={a.values[0]} (ref.)  " + "  ".join(f"{k}={x:.3g}" for k, x in zip(KEYS, ref.mean(0))))
    for v in a.values[1:]:
        d = np.array([R[(v, s)] for s in seeds], float) - ref
        t = d.mean(0) / (d.std(0, ddof=1) / np.sqrt(len(d)))
        print(f"{a.param}={v} - ref.  " + "  ".join(f"{k}={x:+.3g} ({y:+.1f})" for k, x, y in zip(KEYS, d.mean(0), t)))
