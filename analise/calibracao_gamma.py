"""Calibra gamma (smart money) por um alvo externo, não pelo TVPI (B-037).

Alvo: Puri e Zarutskie (2012, J. Finance 67(6), Tabela IV da versão NBER w14250). Firmas com VC e
firmas pareadas sem VC partem com ~21–22 empregados; 5 anos depois, as com VC têm 75,9 e as sem VC 27,8.
Crescimento relativo = (75,9/21,1) / (27,8/22,2) = 2,87.

No modelo: a cada primeira rodada (seed) de uma firma g no mês t0, sorteia uma firma pareada do mesmo
tamanho que nunca recebeu VC (gerador próprio: não mexe no gerador da simulação). Em t0 + 60 meses,
compara o tamanho médio das que sobreviveram nos dois grupos, como a Tabela IV (que segue as firmas
até a primeira saída). Par cuja firma com VC fez IPO/M&A antes de t0 + 60 sai da amostra: depois da
saída o ganho γ some (gamma_half_life = 0) e a firma não é mais "com VC" (B-041; antes entravam ~75%). Uso: python -m analise.calibracao_gamma [--seeds 4] [--gammas 0 0.5 1 2 3]
"""
import argparse
import os
from multiprocessing import Pool

import numpy as np

from modelo.axtell_vc import simulate_vc

TARGET = (75.9 / 21.1) / (27.8 / 22.2)
H = 60  # meses: os 5 anos da Tabela IV


def growth(job):
    gamma, seed = job
    pick = np.random.default_rng(10_000 + seed)
    backed, pending, exited = set(), [], set()  # pending: (t0 + H, firma VC, firma pareada, tam. inicial)
    out = []

    def obs(st):
        t, members = st["t"], st["members"]
        exited.update(g for g, _, _ in st["ev"]["exits"])
        for g, _, kind in st["ev"]["rounds"]:
            if kind != "seed" or g in backed:
                continue
            backed.add(g)
            s0 = len(members[g])
            twins = [h for h, m in members.items() if len(m) == s0 and h not in backed and h not in st["vc"]]
            if twins:
                pending.append((t + H, g, twins[pick.integers(len(twins))], s0))
        while pending and pending[0][0] == t:
            _, g, h, s0 = pending.pop(0)
            # sobreviventes; VC ainda privada (sem IPO/M&A); pareada nunca investida
            if g in members and h in members and h not in backed and g not in exited:
                out.append((s0, len(members[g]), len(members[h])))

    simulate_vc(seed=seed, gamma=gamma, burn_in=1000, observer=obs)
    return gamma, seed, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=4)
    ap.add_argument("--gammas", type=float, nargs="*", default=[0.0, 0.5, 1.0, 2.0, 3.0])
    args = ap.parse_args()
    jobs = [(g, s) for g in args.gammas for s in range(1, args.seeds + 1)]
    with Pool(os.cpu_count()) as pool:
        res = pool.map(growth, jobs, chunksize=1)
    print(f"alvo (Puri e Zarutskie 2012): crescimento relativo em 5 anos = {TARGET:.2f}")
    print("gamma   pares  cresc. VC  cresc. pareada  relativo (ep entre sementes)")
    for g in args.gammas:
        per_seed = []
        pairs = [x for gg, _, o in res if gg == g for x in o]
        for gg, _, o in res:
            if gg == g and o:
                a = np.array(o, float)
                per_seed.append((a[:, 1].mean() / a[:, 0].mean()) / (a[:, 2].mean() / a[:, 0].mean()))
        a = np.array(pairs, float)
        rel = np.array(per_seed)
        print(f"{g:5.2f}  {len(a):6d}  {a[:, 1].mean() / a[:, 0].mean():9.2f}  {a[:, 2].mean() / a[:, 0].mean():14.2f}"
              f"  {rel.mean():8.2f} ({rel.std(ddof=1) / np.sqrt(len(rel)):.2f})")


if __name__ == "__main__":
    main()
