"""Banca B-001: efeito dos cenários de Selic com e sem a janela de IPO (8 sementes, ~8 min).
Uso: python banca/teste_b001_janela_ipo.py"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from multiprocessing import Pool
import numpy as np
from modelo.axtell_vc import simulate_vc, summarize
CFG = {"real": dict(scenario="real"), "const": dict(scenario="selic_const"),
       "smooth": dict(scenario="selic_smooth"), "low": dict(scenario="selic_low"),
       "real_noipo": dict(scenario="real", ipo_selic=-1.0), "const_noipo": dict(scenario="selic_const", ipo_selic=-1.0),
       "smooth_noipo": dict(scenario="selic_smooth", ipo_selic=-1.0), "low_noipo": dict(scenario="selic_low", ipo_selic=-1.0)}
SEEDS = range(1, 9)
def run(job):
    k, s = job
    ts, led = simulate_vc(seed=s, **CFG[k])
    m = summarize(ts, led)
    return k, s, m["output"], m["scaleups"], m["utility"]
if __name__ == "__main__":
    with Pool(os.cpu_count()) as p:
        res = p.map(run, [(k, s) for k in CFG for s in SEEDS], chunksize=1)
    R = {(k, s): (o, sc, u) for k, s, o, sc, u in res}
    for base, alts in [("real", ["const", "smooth", "low"]), ("real_noipo", ["const_noipo", "smooth_noipo", "low_noipo"])]:
        for a in alts:
            for j, name in enumerate(["output", "scaleups", "utility"]):
                d = np.array([R[(a, s)][j] - R[(base, s)][j] for s in SEEDS])
                ref = np.mean([R[(base, s)][j] for s in SEEDS])
                print(f"{a:13s} vs {base:10s} {name:9s} {d.mean()/ref*100:+6.1f}%  t={d.mean()/(d.std(ddof=1)/np.sqrt(len(d))):+.1f}")
