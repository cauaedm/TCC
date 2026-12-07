"""Análise pareada dos experimentos: cada configuração contra a referência do seu experimento.

As configurações usam as mesmas sementes, então a diferença é tirada semente a semente (mesma
economia sorteada; em E1, E3 e E4 a semente só iguala θ e a rede, ver README e B-027). Mostra média
da diferença, erro padrão e t = média / ep. * = p bicaudal < 5% com os graus de liberdade de cada
célula. Com muitas comparações, olhe o padrão e não um t isolado:
† marca o que sobrevive a Benjamini-Hochberg (FDR 5%) entre todas as células do experimento.

Uso: python -m analise.analise_vc [resultados/resultados_vc.csv] [--md resultados/analise_vc.md]
"""
import argparse

import numpy as np
import pandas as pd
from scipy import stats

REFERENCE = {
    "E1": "L=1.0 participating=False antidilution=wa",  # padrão de mercado
    "E2": "scenario=real",
    "E3": "kappa=1.0 f=0.2",
    "E4": "antidilution=wa founder_floor=0.11",
    "E5a": "scenario=real gamma_half_life=36",
    "E5b": "scenario=real gamma_half_life=120",
    "E2c": "scenario=real ipo_selic=-1.0",
    "E2o": "scenario=real ipo_selic=1.0",
}
LEGACY_REFERENCE = {"E4": "antidilution=wa founder_floor=0.15"}  # resultados-v1 (antes da B-038)
METRICS = [("tvpi", "TVPI fundo"), ("dpi", "DPI fundo"), ("common_mult", "comuns/entrada"),
           ("overhang_share", "overhang"), ("scaleups", "scale-ups"), ("output", "produção"),
           ("utility", "bem-estar"), ("refused", "recusas"), ("down_rounds", "down rounds")]


def paired(df, exp):
    d = df[df["exp"] == exp]
    ref_cfg = REFERENCE[exp] if (d["config"] == REFERENCE[exp]).any() else LEGACY_REFERENCE.get(exp)
    ref = d[d["config"] == ref_cfg].set_index("seed")
    rows, cells = [], []  # cells: (linha, métrica, p) para Benjamini-Hochberg
    for cfg, g in d.groupby("config", sort=False):
        g = g.set_index("seed")
        row = {"config": cfg}
        for m, _ in METRICS:
            if cfg == ref_cfg:
                row[m] = f"{g[m].mean():.3g} (ref.)"
                continue
            diff = (g[m] - ref[m]).dropna()
            mu, se = diff.mean(), diff.std(ddof=1) / np.sqrt(len(diff))
            t = mu / se if se > 0 else np.nan
            pval = 2 * stats.t.sf(abs(t), len(diff) - 1)  # g.l. = sementes pareadas - 1 (não fixo em 11)
            row[m] = f"{mu:+.3g} ({t:+.1f}){'*' if pval < 0.05 else ''}"
            if np.isfinite(t):
                cells.append((len(rows), m, pval))
        rows.append(row)
    for (r, m, _), rej in zip(cells, bh_reject([c[2] for c in cells])):
        if rej:
            rows[r][m] += "†"
    return pd.DataFrame(rows).rename(columns=dict(METRICS))


def bh_reject(pvals, q=0.05):
    """Benjamini-Hochberg: True para as hipóteses rejeitadas com FDR q."""
    p = np.asarray(pvals)
    order = np.argsort(p)
    ok = p[order] <= q * np.arange(1, len(p) + 1) / len(p)
    k = ok.nonzero()[0].max() + 1 if ok.any() else 0
    rej = np.zeros(len(p), bool)
    rej[order[:k]] = True
    return rej


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs="?", default="resultados/resultados_vc.csv")
    ap.add_argument("--md", help="grava as tabelas em Markdown")
    args = ap.parse_args()
    # experimentos_vc.py acrescenta ao CSV: uma rodada repetida substitui a anterior (mesma semente)
    df = pd.read_csv(args.csv).drop_duplicates(["exp", "config", "seed"], keep="last")
    if "commit" in df and df["commit"].nunique() > 1:  # CSV antigo (sem a coluna) não tem como saber
        print(f"AVISO: linhas de versões diferentes do código: {sorted(df['commit'].unique())}")
    out = []
    for exp in REFERENCE:
        if (df["exp"] == exp).any():
            tab = paired(df, exp)
            out.append(f"### {exp}: diferença para a referência (t entre parênteses, * = p < 5%, † = BH 5%)\n\n"
                       + tab.to_markdown(index=False))
            print(f"\n=== {exp}\n" + tab.to_string(index=False))
    if args.md:
        with open(args.md, "w", encoding="utf-8") as fh:
            fh.write("\n\n".join(out) + "\n")
        print(f"\ntabelas: {args.md}")


if __name__ == "__main__":
    assert list(bh_reject([0.01, 0.04, 0.03, 0.5])) == [True, False, False, False]
    assert list(bh_reject([0.01, 0.02, 0.03, 0.04])) == [True] * 4
    main()
