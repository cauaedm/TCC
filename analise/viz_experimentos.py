"""Visualização 3D interativa dos experimentos (Plotly), num único HTML offline.

  1. Mapa de trade-offs: cada configuração é um ponto no espaço fundo x fundadores x economia
     (TVPI, valor dos comuns por unidade de valor na entrada, produção média), com barras de
     erro 3D de 1 erro padrão; tamanho = fração de firmas com comuns zerados.
  2. Cubo das cláusulas (E1): preferência x participação x antidiluição; tamanho = mortalidade,
     cor = valor dos comuns.
  3. Paisagem do fundo (E3): superfícies de TVPI e mortalidade sobre prêmio (kappa) x cheque (f).
  4. Contrafactuais de juros (E2): diferença de cada cenário para o real, com erro padrão.

Uso: python -m analise.viz_experimentos [resultados/resultados_vc.csv] [--out figuras/experimentos_3d.html]
"""
import argparse
import ast
import os

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
from plotly.subplots import make_subplots

EXP_COLORS = {"E1": "#e8343f", "E2": "#2e86de", "E3": "#f5a623", "E4": "#8e44ad"}
FONT = dict(family="Inter, Segoe UI, sans-serif", size=13)


def parse_config(s):
    out = {}
    for kv in s.split():
        k, v = kv.split("=", 1)
        try:
            out[k] = ast.literal_eval(v)
        except (ValueError, SyntaxError):
            out[k] = v
    return out


def aggregate(df):
    metrics = [c for c in df.columns if c not in ("exp", "config", "seed")]
    g = df.groupby(["exp", "config"], sort=False)[metrics]
    mean, se = g.mean(), g.std(ddof=1) / np.sqrt(g.count())
    return mean.join(se, rsuffix="_se").reset_index(), metrics


def fig_tradeoffs(agg):
    fig = go.Figure()
    smax = agg["overhang_share"].max() or 1
    for exp, d in agg.groupby("exp", sort=False):
        fig.add_trace(go.Scatter3d(
            x=d["tvpi"], y=d["common_mult"], z=d["output"], mode="markers", name=exp,
            marker=dict(size=6 + 22 * d["overhang_share"] / smax, color=EXP_COLORS.get(exp, "#555"),
                        opacity=0.85, line=dict(width=1, color="white")),
            error_x=dict(array=d["tvpi_se"], thickness=1.5), error_y=dict(array=d["common_mult_se"], thickness=1.5),
            error_z=dict(array=d["output_se"], thickness=1.5),
            text=d["config"],
            hovertemplate="<b>%{text}</b><br>TVPI %{x:.2f}<br>comuns/valor de entrada %{y:.2f}"
                          "<br>produção %{z:.0f}<extra>" + exp + "</extra>"))
    fig.update_layout(title="Mapa de trade-offs: fundo x fundadores x economia (tamanho = overhang)",
                      scene=dict(xaxis_title="TVPI do fundo", yaxis_title="valor dos comuns / valor de entrada",
                                 zaxis_title="produção média da economia"),
                      height=720, font=FONT, legend=dict(title="experimento"))
    return fig


def fig_clause_cube(agg):
    d = agg[agg["exp"] == "E1"].copy()
    if d.empty:
        return None
    cfg = d["config"].map(parse_config)
    order = {"none": 0, "wa": 1, "ratchet": 2}
    d["x"] = cfg.map(lambda c: c["L"])
    d["y"] = cfg.map(lambda c: int(c["participating"]))
    d["z"] = cfg.map(lambda c: order[c["antidilution"]])
    fig = go.Figure(go.Scatter3d(
        x=d["x"], y=d["y"], z=d["z"], mode="markers+text",
        text=[f"morte {m:.0%}" for m in d["death_rate"]], textposition="top center",
        marker=dict(size=10 + 60 * d["death_rate"], color=d["common_mult"], colorscale="Plasma",
                    colorbar=dict(title="comuns /<br>valor de entrada"), line=dict(width=1, color="white")),
        customdata=np.c_[d["tvpi"], d["tvpi_se"], d["death_rate_se"], d["overhang_share"]],
        hovertext=d["config"],
        hovertemplate="<b>%{hovertext}</b><br>TVPI %{customdata[0]:.2f} ± %{customdata[1]:.2f}"
                      "<br>mortalidade ± %{customdata[2]:.2f}<br>overhang %{customdata[3]:.0%}<extra></extra>"))
    fig.update_layout(title="Cubo das cláusulas (E1): tamanho = mortalidade das investidas, cor = valor dos comuns",
                      scene=dict(xaxis=dict(title="preferência (x)", tickvals=[1, 2], ticktext=["1x", "2x"]),
                                 yaxis=dict(title="participativa", tickvals=[0, 1], ticktext=["não", "sim"]),
                                 zaxis=dict(title="antidiluição", tickvals=[0, 1, 2],
                                            ticktext=["nenhuma", "weighted avg", "full ratchet"])),
                      height=720, font=FONT)
    return fig


def fig_fund_landscape(agg):
    d = agg[agg["exp"] == "E3"].copy()
    if d.empty:
        return None
    cfg = d["config"].map(parse_config)
    d["kappa"], d["f"] = cfg.map(lambda c: c["kappa"]), cfg.map(lambda c: c["f"])
    K, F = sorted(d["kappa"].unique()), sorted(d["f"].unique())
    grid = lambda col: d.pivot(index="f", columns="kappa", values=col).loc[F, K].values
    fig = make_subplots(rows=1, cols=2, specs=[[{"type": "surface"}, {"type": "surface"}]],
                        subplot_titles=("TVPI do fundo", "mortalidade das investidas"))
    fig.add_trace(go.Surface(x=K, y=F, z=grid("tvpi"), colorscale="Viridis", showscale=False,
                             contours=dict(z=dict(show=True, usecolormap=True, project_z=True))), 1, 1)
    fig.add_trace(go.Surface(x=K, y=F, z=grid("death_rate"), colorscale="Inferno", showscale=False,
                             contours=dict(z=dict(show=True, usecolormap=True, project_z=True))), 1, 2)
    axes = dict(xaxis_title="prêmio por excesso de dinheiro (kappa)", yaxis_title="fração comprada (f)")
    fig.update_layout(title="Paisagem do fundo (E3): disciplina de preço x tamanho do cheque",
                      scene=dict(**axes, zaxis_title="TVPI"), scene2=dict(**axes, zaxis_title="mortalidade"),
                      height=640, font=FONT)
    return fig


def fig_counterfactuals(df):
    d = df[df["exp"] == "E2"]
    if d.empty:
        return None
    base = d[d["config"] == "scenario='real'"] if (d["config"] == "scenario='real'").any() else d[d["config"] == "scenario=real"]
    metrics = [("scaleups", "scale-ups (20+ agentes)"), ("death_rate", "mortalidade das investidas"),
               ("overhang_share", "fração com comuns zerados"), ("tvpi", "TVPI do fundo")]
    fig = make_subplots(rows=1, cols=len(metrics), subplot_titles=[m[1] for m in metrics], shared_yaxes=True)
    for j, (m, _) in enumerate(metrics, 1):
        rows = []
        for cfg, g in d.groupby("config", sort=False):
            if cfg == base["config"].iloc[0]:
                continue
            delta = g.set_index("seed")[m] - base.set_index("seed")[m]  # mesma semente: pareado
            rows.append((cfg.replace("scenario=", "").replace("'", ""), delta.mean(), delta.std(ddof=1) / np.sqrt(len(delta))))
        lab, mu, se = zip(*rows)
        fig.add_trace(go.Bar(y=lab, x=mu, orientation="h", error_x=dict(array=se),
                             marker_color=["#2e86de" if v >= 0 else "#e8343f" for v in mu], showlegend=False), 1, j)
    fig.update_layout(title="Contrafactuais de juros (E2): diferença para a trajetória real, pareada por semente",
                      height=460, font=FONT, bargap=0.35)
    return fig


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs="?", default="resultados/resultados_vc.csv")
    ap.add_argument("--out", default=os.path.join("figuras", "experimentos_3d.html"))
    args = ap.parse_args()
    df = pd.read_csv(args.csv).drop(columns="commit", errors="ignore")  # coluna de texto (versão do código)
    agg, _ = aggregate(df)
    figs = [f for f in (fig_tradeoffs(agg), fig_clause_cube(agg), fig_fund_landscape(agg), fig_counterfactuals(df)) if f]
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    parts = [pio.to_html(f, full_html=False, include_plotlyjs=(i == 0)) for i, f in enumerate(figs)]
    html = ("<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'><title>Experimentos Axtell-VC</title>"
            "<meta name='viewport' content='width=device-width'></head><body style='margin:0 16px;font-family:Inter,"
            "Segoe UI,sans-serif'>" + "".join(parts) + "</body></html>")
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(html)
    print(f"{len(figs)} figuras: {args.out}")


if __name__ == "__main__":
    main()
