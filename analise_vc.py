"""Análise pareada dos experimentos: cada configuração contra a referência do seu experimento.

As configurações usam as mesmas sementes, então a diferença é tirada semente a semente (mesma
economia sorteada). Mostra média da diferença, erro padrão e t = média / ep. |t| > 2,2 (11 graus de
liberdade) ~ significativo a 5%. Com muitas comparações, olhe o padrão e não um t isolado.

Uso: python analise_vc.py [resultados_vc.csv] [--md analise_vc.md]
"""
import argparse

import numpy as np
import pandas as pd

REFERENCE = {
    "E1": "L=1.0 participating=False antidilution=wa",  # padrão de mercado
    "E2": "scenario=real",
    "E3": "kappa=1.0 f=0.2",
    "E4": "antidilution=wa founder_floor=0.15",
    "E5a": "scenario=real gamma_half_life=36",
    "E5b": "scenario=real gamma_half_life=120",
}
METRICS = [("tvpi", "TVPI fundo"), ("dpi", "DPI fundo"), ("common_mult", "comuns/entrada"),
           ("overhang_share", "overhang"), ("scaleups", "scale-ups"), ("output", "produção"),
           ("utility", "bem-estar"), ("refused", "recusas"), ("down_rounds", "down rounds")]


def paired(df, exp):
    d = df[df["exp"] == exp]
    ref = d[d["config"] == REFERENCE[exp]].set_index("seed")
    rows = []
    for cfg, g in d.groupby("config", sort=False):
        g = g.set_index("seed")
        row = {"config": cfg}
        for m, _ in METRICS:
            if cfg == REFERENCE[exp]:
                row[m] = f"{g[m].mean():.3g} (ref.)"
                continue
            diff = (g[m] - ref[m]).dropna()
            mu, se = diff.mean(), diff.std(ddof=1) / np.sqrt(len(diff))
            t = mu / se if se > 0 else np.nan
            star = "*" if abs(t) > 2.2 else ""
            row[m] = f"{mu:+.3g} ({t:+.1f}){star}"
        rows.append(row)
    return pd.DataFrame(rows).rename(columns=dict(METRICS))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs="?", default="resultados_vc.csv")
    ap.add_argument("--md", help="grava as tabelas em Markdown")
    args = ap.parse_args()
    # experimentos_vc.py acrescenta ao CSV: uma rodada repetida substitui a anterior (mesma semente)
    df = pd.read_csv(args.csv).drop_duplicates(["exp", "config", "seed"], keep="last")
    out = []
    for exp in REFERENCE:
        if (df["exp"] == exp).any():
            tab = paired(df, exp)
            out.append(f"### {exp}: diferença para a referência (t entre parênteses, * = |t| > 2,2)\n\n"
                       + tab.to_markdown(index=False))
            print(f"\n=== {exp}\n" + tab.to_string(index=False))
    if args.md:
        with open(args.md, "w", encoding="utf-8") as fh:
            fh.write("\n\n".join(out) + "\n")
        print(f"\ntabelas: {args.md}")


if __name__ == "__main__":
    main()
