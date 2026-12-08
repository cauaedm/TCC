"""Experimentos com axtell_vc.py. Cada configuração roda com várias sementes, em paralelo.

  E1 cláusulas:  preferência L (1x, 2x), participativa ou não, antidiluição (none, wa, ratchet)
  E2 indicador:  trajetórias contrafactuais de Selic e Fed Funds, janela de IPO
  E3 fundos:     disciplina de preço (kappa) e tamanho do cheque (f)
  E4 robustez:   piso do fundador e peso das ações na renda (rho)
  E5 robustez:   janela de IPO com o ganho do VC decaindo após a saída (meia-vida 36 e 120 meses)
  E2c/E2o:       cenários de Selic com a janela de IPO sempre fechada / sempre aberta (B-001)

Métricas na janela jan/2019 a nov/2026, coortes investidas nessa janela (com NAV no fim).
Uso: python -m analise.experimentos_vc [E1 E2 E3 E4 E5a E5b] [--seeds 12]  (sem argumentos: todos)
Saída: resultados/resultados_vc.csv (uma linha por rodada, com o commit que a gerou) e tabelas no terminal (média ± erro padrão).
"""
import argparse
import csv
import os
import subprocess
from multiprocessing import Pool

import numpy as np

from modelo.axtell_vc import simulate_vc, summarize

EXPERIMENTS = {
    "E1": [dict(L=L, participating=pa, antidilution=ad)
           for L in (1.0, 2.0) for pa in (False, True) for ad in ("none", "wa", "ratchet")],
    "E2": [dict(scenario=s) for s in ("real", "selic_const", "selic_smooth", "selic_low",
                                      "ff_const", "both_const")]
          + [dict(scenario="real", ipo_selic=1.0)],  # janela de IPO sempre aberta
    "E3": [dict(kappa=k, f=f) for k in (0.0, 1.0, 3.0) for f in (0.10, 0.20, 0.35)],
    "E4": [dict(antidilution=ad, founder_floor=fl) for ad in ("wa", "ratchet") for fl in (0.0, 0.11, 0.30)]
          + [dict(antidilution=ad, rho=rho) for ad in ("wa", "ratchet") for rho in (0.0, 0.03)],
    # robustez do E2/IPO: o ganho de produtividade do VC decai depois da saída em vez de sumir
    "E5a": [dict(scenario="real", gamma_half_life=36), dict(scenario="real", ipo_selic=1.0, gamma_half_life=36)],
    "E5b": [dict(scenario="real", gamma_half_life=120), dict(scenario="real", ipo_selic=1.0, gamma_half_life=120)],
    # B-001: os cenários de Selic com a janela de IPO fixa (fechada / sempre aberta), para separar o
    # efeito dos juros do canal de saída (a Selic decide por quantos meses a janela abre)
    "E2c": [dict(scenario=s, ipo_selic=-1.0) for s in ("real", "selic_const", "selic_smooth", "selic_low")],
    "E2o": [dict(scenario=s, ipo_selic=1.0) for s in ("real", "selic_const", "selic_smooth", "selic_low")],
}
METRICS = ["tvpi", "dpi", "death_rate", "exit_rate", "overhang_share", "common_mult",
           "refused", "down_rounds", "deals", "scaleups", "output", "utility"]


def run(job):
    exp, cfg, seed = job
    ts, ledger = simulate_vc(seed=seed, **cfg)
    return exp, cfg, seed, summarize(ts, ledger, from_t=0)


def code_version():
    """Commit que gerou o resultado; "-sujo" se havia mudança não commitada no código."""
    git = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True,
                                    cwd=os.path.dirname(os.path.abspath(__file__))).stdout.strip()
    rev = git("rev-parse", "--short", "HEAD") or "sem-git"
    # ":/" = pathspec a partir da raiz: com cwd em analise/, "*.py" só via analise/ (B-042)
    return rev + ("-sujo" if git("status", "--porcelain", "--", ":/*.py") else "")


def label(cfg):
    return " ".join(f"{k}={v}" for k, v in cfg.items())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("exps", nargs="*", default=list(EXPERIMENTS))
    ap.add_argument("--seeds", type=int, default=12)
    ap.add_argument("--out", default="resultados/resultados_vc.csv")
    args = ap.parse_args()
    header = ["exp", "config", "seed"] + METRICS + ["commit"]
    new = not os.path.exists(args.out)
    if not new:
        with open(args.out, encoding="utf-8") as fh:
            if next(csv.reader(fh)) != header:
                raise SystemExit(f"{args.out} tem outro cabeçalho (gerado por outra versão): use --out <novo>.csv")
    jobs = [(e, c, s) for e in args.exps for c in EXPERIMENTS[e] for s in range(1, args.seeds + 1)]
    with Pool(os.cpu_count()) as pool:
        res = pool.map(run, jobs, chunksize=1)
    rev = code_version()
    with open(args.out, "a", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(header)
        for e, c, s, m in res:
            w.writerow([e, label(c), s] + [m[k] for k in METRICS] + [rev])

    for e in args.exps:
        print(f"\n=== {e}  (média ± erro padrão, {args.seeds} sementes)")
        print("config".ljust(42) + "".join(k[:11].rjust(13) for k in METRICS))
        for c in EXPERIMENTS[e]:
            R = np.array([[m[k] for k in METRICS] for e2, c2, _, m in res if e2 == e and c2 == c], float)
            mu, se = np.nanmean(R, 0), np.nanstd(R, 0, ddof=1) / np.sqrt(len(R))
            print(label(c)[:42].ljust(42) + "".join(f"{a:7.3f}±{b:<5.3f}" for a, b in zip(mu, se)))


if __name__ == "__main__":
    main()
