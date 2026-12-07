"""Gráficos da apresentação, gerados a partir de resultados_vc.csv e figuras/vc_ciclo_anual.csv.

Diferenças pareadas por semente contra a referência de cada experimento, com IC de 95%
(t de Student com os graus de liberdade de cada comparação). Rode figuras_vc.py antes (gera o ciclo anual).
Uso: python -m analise.figuras_deck  ->  figuras/deck/*.png
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from analise.analise_vc import REFERENCE as REF
from analise.figuras_vc import DEALROOM
from modelo.axtell_vc import load_rates

NAVY, BLUE, LBLUE, GRAY, LGRAY, ORANGE = "#0B1F3A", "#1F5BD8", "#9DB8F0", "#8A94A6", "#D9DDE3", "#D9622B"
OUT = os.path.join("figuras", "deck")
T95 = 2.2  # t crítico, 11 g.l. (12 sementes), nos gráficos que não usam paired()
SLOT = (11.6, 5.6)  # polegadas = espaço do gráfico no slide (1160 x 560 px) a 100 px/pol.
plt.rcParams.update({
    "font.family": "Arial", "font.size": 16, "axes.edgecolor": GRAY, "axes.labelcolor": NAVY,
    "xtick.color": NAVY, "ytick.color": NAVY, "text.color": NAVY, "axes.spines.top": False,
    "axes.spines.right": False, "axes.titlesize": 17, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "legend.frameon": False, "savefig.dpi": 200, "savefig.bbox": "tight", "savefig.facecolor": "white",
})

DF = pd.read_csv(os.path.join("resultados", "resultados_vc.csv")).drop_duplicates(["exp", "config", "seed"], keep="last")


def paired(exp, cfg, metric, pct=False):
    """Média da diferença pareada, meia-largura do IC 95% (em % da referência se pct)."""
    d = DF[DF.exp == exp]
    ref = d[d.config == REF[exp]].set_index("seed")[metric]
    x = d[d.config == cfg].set_index("seed")[metric]
    diff = (x - ref).dropna()
    mu, hw = diff.mean(), stats.t.ppf(0.975, len(diff) - 1) * diff.std(ddof=1) / np.sqrt(len(diff))
    if pct:
        mu, hw = 100 * mu / ref.mean(), 100 * hw / ref.mean()
    return mu, hw


def br(txt):
    """Número no padrão brasileiro: vírgula decimal e sinal de menos tipográfico."""
    return txt.replace(".", ",").replace("-", "−")


def save(fig, name):
    for ax in fig.axes:
        for axis in (ax.xaxis, ax.yaxis):
            if isinstance(axis.get_major_formatter(), matplotlib.ticker.ScalarFormatter):
                axis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: br(f"{v:g}")))
    os.makedirs(OUT, exist_ok=True)
    fig.savefig(os.path.join(OUT, name))
    plt.close(fig)
    print("figura:", os.path.join(OUT, name))


def forest(ax, labels, mus, hws, colors, unit=""):
    y = np.arange(len(labels))[::-1]
    ax.barh(y, mus, xerr=hws, color=colors, height=0.6, error_kw=dict(ecolor=NAVY, capsize=5, lw=1.5))
    ax.axvline(0, color=NAVY, lw=1.2)
    ax.set_yticks(y, labels)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0, pad=24)
    lo, hi = min(m - h for m, h in zip(mus, hws)), max(m + h for m, h in zip(mus, hws))
    pad = 0.08 * (hi - lo)
    for yi, m, h in zip(y, mus, hws):
        x = m + h + pad if m >= 0 else m - h - pad
        ax.text(x, yi, br(f"{m:+.0f}{unit}" if unit == "%" else f"{m:+.2f}"), va="center",
                ha="left" if m >= 0 else "right", fontsize=15, fontweight="bold")
    ax.set_xlim(lo - 4 * pad, hi + 4 * pad)


def boom():
    t, S, F = load_rates()
    years = list(DEALROOM)
    sel = [100 * S[i * 12:(i + 1) * 12].mean() for i in range(len(years))]
    ff = [100 * F[i * 12:(i + 1) * 12].mean() for i in range(len(years))]
    fig, (a, b) = plt.subplots(1, 2, figsize=SLOT, gridspec_kw=dict(width_ratios=[1.15, 1], wspace=0.25))
    vals = [DEALROOM[y] for y in years]
    a.bar(years, vals, color=[NAVY if y == 2021 else LGRAY for y in years], width=0.65)
    for y, v in zip(years, vals):
        a.text(y, v + 0.2, br(f"{v:.1f}"), ha="center", fontsize=15, fontweight="bold" if y == 2021 else "normal")
    a.set_title("VC investido no Brasil, US$ bi", pad=30)
    a.set_ylim(0, 11)
    a.set_yticks([])
    a.spines["left"].set_visible(False)
    b.plot(years, sel, "-o", color=NAVY, lw=3, label="Selic (média do ano)")
    b.plot(years, ff, "-o", color=BLUE, lw=3, label="Fed Funds (média do ano)")
    b.set_title("Juros, % ao ano")
    b.legend(loc="upper left", fontsize=14)
    b.set_ylim(0, 20)
    b.grid(axis="y", color=LGRAY)
    for ax in (a, b):
        ax.set_xticks(years)
    save(fig, "boom.png")


def validacao():
    c = pd.read_csv(os.path.join("figuras", "vc_ciclo_anual.csv"))
    fig, (a, b) = plt.subplots(1, 2, figsize=SLOT, gridspec_kw=dict(width_ratios=[1.15, 1], wspace=0.25))
    a.plot(c.ano, c.real_2019, "-o", color=NAVY, lw=3, label="Dealroom (real)")
    a.plot(c.ano, c.modelo_2019, "--s", color=BLUE, lw=3, label="Modelo (12 sementes)")
    a.fill_between(c.ano, c.modelo_2019 - T95 * c.modelo_ep, c.modelo_2019 + T95 * c.modelo_ep, color=LBLUE, alpha=0.5)
    a.set_title("VC investido no ano, 2019 = 1")
    a.legend(loc="upper right", fontsize=14)
    a.set_ylim(0, 5)
    a.grid(axis="y", color=LGRAY)
    b.bar(c.ano, 100 * c.overhang, yerr=100 * T95 * c.overhang_ep, color=[NAVY if y == 2022 else LGRAY for y in c.ano],
          width=0.65, error_kw=dict(ecolor=GRAY, capsize=4))
    for y, v in zip(c.ano, c.overhang):
        b.text(y, 100 * v + 3, f"{100 * v:.0f}%", ha="center", fontsize=15, fontweight="bold" if y == 2022 else "normal")
    b.set_title("Investidas com fundador valendo zero, %")
    b.set_ylim(0, 75)
    b.set_yticks([])
    b.spines["left"].set_visible(False)
    for ax in (a, b):
        ax.set_xticks(c.ano)
    save(fig, "validacao.png")


def cheque():
    d = DF[DF.exp == "E3"].groupby("config")[["tvpi", "scaleups"]].mean()
    ks, fs = [0.0, 1.0, 3.0], [0.1, 0.2, 0.35]
    fig, axes = plt.subplots(1, 2, figsize=SLOT, gridspec_kw=dict(wspace=0.35))
    for ax, (m, title, fmt) in zip(axes, [("tvpi", "TVPI do fundo", "{:.2f}x"), ("scaleups", "Scale-ups (firmas 10+)", "{:.1f}")]):
        M = np.array([[d.loc[f"kappa={k} f={f}", m] for f in fs] for k in ks])
        ax.imshow(M, cmap="Blues", vmin=M.min() - 0.25 * np.ptp(M), vmax=M.max())
        for i in range(3):
            for j in range(3):
                dark = M[i, j] > M.min() + 0.6 * np.ptp(M)
                ax.text(j, i, br(fmt.format(M[i, j])), ha="center", va="center", fontsize=18, fontweight="bold",
                        color="white" if dark else NAVY)
        for (i, j, col) in [(0, 0, NAVY), (2, 2, ORANGE)]:
            ax.add_patch(plt.Rectangle((j - 0.48, i - 0.48), 0.96, 0.96, fill=False, ec=col, lw=4))
        ax.set_xticks(range(3), ["10%", "20%", "35%"])
        ax.set_yticks(range(3), ["0 (justo)", "1", "3 (alto)"] if ax is axes[0] else [])
        ax.set_xlabel("Fração comprada por rodada")
        if ax is axes[0]:
            ax.set_ylabel("Prêmio de valuation")
        ax.set_title(title)
        for s in ax.spines.values():
            s.set_visible(False)
        ax.tick_params(length=0)
    save(fig, "cheque.png")


def playbook():
    metrics = [("tvpi", "TVPI do fundo"), ("dpi", "DPI do fundo"), ("common_mult", "Valor dos fundadores"),
               ("scaleups", "Scale-ups"), ("output", "Produção"), ("utility", "Bem-estar")]
    fig, ax = plt.subplots(figsize=SLOT)
    y = np.arange(len(metrics))[::-1]
    for off, cfg, col, lab in [(0.2, "kappa=0.0 f=0.1", BLUE, "Disciplina: preço justo, cheque de 10%"),
                               (-0.2, "kappa=3.0 f=0.35", ORANGE, "Playbook 2021: prêmio alto, cheque de 35%")]:
        r = [paired("E3", cfg, m, pct=True) for m, _ in metrics]
        mus, hws = [a for a, _ in r], [b for _, b in r]
        ax.barh(y + off, mus, xerr=hws, height=0.38, color=col, label=lab, error_kw=dict(ecolor=NAVY, capsize=4, lw=1.2))
        for yi, m, h in zip(y + off, mus, hws):
            ax.text(m + h + 2 if m >= 0 else m - h - 2, yi, br(f"{m:+.0f}%"), va="center", ha="left" if m >= 0 else "right", fontsize=14)
    ax.axvline(0, color=NAVY, lw=1.2)
    ax.set_yticks(y, [l for _, l in metrics])
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.set_xlim(-75, 100)
    ax.set_xlabel("Diferença para a referência (prêmio 1, cheque de 20%), %")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=1, fontsize=15)
    save(fig, "playbook.png")


CLAUSES = [("L=1.0 participating=False antidilution=none", "1x, sem antidiluição"),
           ("L=1.0 participating=False antidilution=ratchet", "1x, full ratchet"),
           ("L=1.0 participating=True antidilution=none", "1x participativa"),
           ("L=2.0 participating=False antidilution=wa", "2x"),
           ("L=2.0 participating=True antidilution=none", "2x participativa"),
           ("L=2.0 participating=True antidilution=ratchet", "2x part. + ratchet")]


def clausulas():
    fig, axes = plt.subplots(1, 3, figsize=SLOT, sharey=True, gridspec_kw=dict(wspace=0.12))
    labels = [l for _, l in CLAUSES]
    panels = [("common_mult", True, "Fundadores, %", ORANGE),
              ("output", True, "Produção, %", NAVY),
              ("tvpi", False, "TVPI do fundo", BLUE)]
    for ax, (m, pct, title, color) in zip(axes, panels):
        r = [paired("E1", c, m, pct=pct) for c, _ in CLAUSES]
        cols = [color if abs(mu) > h else LGRAY for mu, h in r]  # cinza = IC de 95% cruza zero
        forest(ax, labels, [mu for mu, _ in r], [h for _, h in r], cols, unit="%" if pct else "")
        ax.set_title(title)
    axes[1].set_xlim(axes[0].get_xlim())  # mesma escala: mostra que a produção não se move
    save(fig, "clausulas.png")


def ratchet():
    d = DF[DF.exp == "E1"]
    groups = [("L=1.0 participating=False", "1x não participativa"), ("L=2.0 participating=True", "2x participativa")]
    kinds = [("none", "Sem antidiluição", LGRAY), ("wa", "Weighted average", LBLUE), ("ratchet", "Full ratchet", NAVY)]
    fig, axes = plt.subplots(1, 2, figsize=SLOT, gridspec_kw=dict(wspace=0.25))
    for ax, (m, title) in zip(axes, [("refused", "Rodadas recusadas"), ("down_rounds", "Down rounds feitos")]):
        for gi, (g, _) in enumerate(groups):
            for ki, (k, lab, col) in enumerate(kinds):
                v = d[d.config == f"{g} antidilution={k}"][m]
                x = gi + (ki - 1) * 0.27
                ax.bar(x, v.mean(), 0.25, yerr=T95 * v.std(ddof=1) / np.sqrt(len(v)), color=col,
                       label=lab if gi == 0 else None, error_kw=dict(ecolor=GRAY, capsize=4))
                ci = T95 * v.std(ddof=1) / np.sqrt(len(v))
                ax.text(x, v.mean() + ci + 3, f"{v.mean():.0f}", ha="center", fontsize=14)
        ax.set_xticks(range(2), [l for _, l in groups])
        ax.set_title(title + ", 2019–2026", pad=16)
        ax.set_yticks([])
        ax.spines["left"].set_visible(False)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3)
    fig.subplots_adjust(top=0.9)
    save(fig, "ratchet.png")


def juros():
    sc = [("scenario=selic_const", "Selic fixa na média (9,8%)"), ("scenario=selic_smooth", "Selic, metade da oscilação"),
          ("scenario=selic_low", "Selic 4 p.p. mais baixa"), ("scenario=ff_const", "Fed Funds fixo na média"),
          ("scenario=both_const", "Selic e Fed fixos")]
    fig, (a, b) = plt.subplots(1, 2, figsize=SLOT, sharey=True, gridspec_kw=dict(wspace=0.08))
    labels = [l for _, l in sc]
    out = [paired("E2", c, "output", pct=True) for c, _ in sc]
    tv = [paired("E2", c, "tvpi") for c, _ in sc]
    sig = lambda r, c: [c if abs(m) > h else LGRAY for m, h in r]
    forest(a, labels, [m for m, _ in out], [h for _, h in out], sig(out, NAVY), unit="%")
    a.set_title("Produção, %")
    forest(b, labels, [m for m, _ in tv], [h for _, h in tv], sig(tv, BLUE))
    b.set_title("TVPI do fundo (diferença)")
    save(fig, "juros.png")


if __name__ == "__main__":
    boom()
    validacao()
    cheque()
    playbook()
    clausulas()
    ratchet()
    juros()
