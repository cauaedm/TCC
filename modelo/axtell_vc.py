"""Extensão do modelo de Axtell (1999) com capital de risco, cláusulas de term sheet e juros reais.

Base: axtell_firms.py com a ordem de atualização "furtado" (a mais próxima do artigo original) e o
tempo de Axtell (2013): 1 período = 1 mês, 4% dos agentes ativados por mês. No caso base de 1999
(todos ativados por período) uma firma que chega a 10 agentes vive ~7 períodos; com 4% ao mês, ~15 anos.
O que se acrescenta:

* Patrimônio (equity). Os membros de uma firma são donos das ações comuns. O valor de mercado
  da firma é V = m(r) * O + caixa, com múltiplo de Gordon m(r) = 1 / (r + spread). Cada membro
  soma à renda do período rho * (parte dos comuns) / N. Assim, esforço e escolha de firma
  respondem ao valor das ações e às cláusulas.
* Fundos. Orçamento por período B(t) = B0 * exp(-0.049 (Selic - ref) - 0.334 (FF - ref)).
  Coeficientes estimados por log(VC Brasil) ~ Selic + Fed Funds + tendência, 2017 a 2025
  (Dealroom, BCB, FRED; n = 9, R2 = 0.79). Quando sobra dinheiro, os fundos pagam um prêmio de
  valuation pi = kappa * max(0, B/B0 - 1). É o "dinheiro demais infla o valuation".
  A tendência da regressão (+0.226 por ano) NÃO entra em B(t): o orçamento só responde aos juros.
* Rodadas. O fundo compra uma fração f: aporte I = f/(1-f) * V_pre, com V_pre = m*O*(1+pi).
  O caixa entra na firma e é queimado em T períodos como renda extra dos membros (salários).
  Quando o caixa está perto do fim, a firma pede nova rodada. Rodada a preço menor que o
  pós-money anterior é down round e aciona a antidiluição.
* Cláusulas. Preferência de liquidação L x (participativa ou não) e antidiluição
  (none / wa = weighted average broad-based / ratchet = full ratchet).
* Fundador. Recusa rodada se a fração dos comuns depois dela ficar abaixo de um piso. É o
  "evitar down round" que a imprensa registrou no Brasil em 2022: a firma fica sem caixa.
* Saídas. IPO só com a janela aberta (Selic <= 7%) e V >= V_ipo; M&A com probabilidade q por
  período. A firma que esvazia é liquidada: o fundo recupera min(caixa, preferência).

Uso (da raiz do repositório): python -m modelo.axtell_vc
     (os experimentos ficam em analise/experimentos_vc.py)
"""
import csv
import json
import math
import os
from collections import defaultdict

import numpy as np

from modelo.axtell_firms import EFFORT

# dados fora do repositório, em ../Dados (irmã de Codigo); TCC_DADOS troca o caminho
DADOS = os.environ.get("TCC_DADOS") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Dados")

BASE = dict(
    A=1000, a=1.0, b=1.0, beta=2.0, friends=2,
    act=0.04,                  # fração de agentes ativados por mês (Axtell 2013; Furtado et al.)
    burn_in=2000,              # meses com juros de jan/2019, antes da trajetória real
    spread=0.04,               # m(r) = 1/(r + spread): m(6.5%) = 9.5, m(2%) = 16.7, m(15%) = 5.3
    rho=0.01,                  # fração do valor das ações percebida como renda por período
    B0=30.0,                   # orçamento dos fundos por período, nos juros de referência
    eta_selic=4.9, eta_ff=33.4,  # semi-elasticidades estimadas (por unidade de taxa, não p.p.)
    kappa=1.0,                 # prêmio de valuation por excesso de dinheiro
    f=0.20,                    # fração comprada por rodada
    L=1.0, participating=False, antidilution="wa",
    founder_floor=0.11,        # fração mínima dos comuns para o fundador aceitar a rodada. Âncora: fundadores
                               # têm 11,1% dos votos no IPO (Broughman e Fried 2018, Tab. 5); não é um limiar de recusa
    follow_min=0.25,           # fundo não acompanha se V_pre < follow_min * pós-money anterior
    T=18,                      # meses de caixa por rodada
    gamma_half_life=0,         # meses de meia-vida do ganho depois da saída (0 = some na saída)
    gamma=3.0,                 # "smart money": firma investida produz com b*(1+gamma). Calibrado pelo
                               # crescimento em 5 anos com VC x pareadas sem VC = 2,87 (Puri e Zarutskie 2012,
                               # Tab. IV); ver calibracao_gamma.py. gamma=1 (calibrado antes pelo TVPI) dá 1,73
    s_min=5,                   # tamanho mínimo para a primeira rodada
    V_ipo=800.0, ipo_selic=0.07,
    q_ma=0.0043,               # M&A por mês: ~5%/ano, metade dos ~10%/ano de IPO+aquisição (Cochrane 2005, §7.1, Tab. 1)
    scenario="real",
)


def load_rates():
    """Selic meta (BCB, série 432) e Fed Funds (FRED), médias mensais de jan/2019 a nov/2026."""
    sel = defaultdict(list)
    with open(os.path.join(DADOS, "bcb_selic_meta_432.json"), encoding="utf-8") as fh:
        for x in json.load(fh):
            d, m, y = x["data"].split("/")
            sel[(int(y), int(m))].append(float(x["valor"]) / 100)
    ff = {}
    with open(os.path.join(DADOS, "fred_fedfunds.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            y, m = int(r["observation_date"][:4]), int(r["observation_date"][5:7])
            ff[(y, m)] = float(r["FEDFUNDS"]) / 100
    months = [(y, m) for y in range(2019, 2027) for m in range(1, 13) if (y, m) <= (2026, 11)]
    falta = [k for k in months if not sel[k] or k not in ff]  # B-044: mês sem dado viraria NaN calado
    assert not falta, f"meses sem Selic ou Fed Funds em {DADOS}: {falta}"
    return months, np.array([np.mean(sel[k]) for k in months]), np.array([ff[k] for k in months])


def rate_path(scenario):
    """Trajetórias contrafactuais. Todas mantêm a média da Selic real (as fixas ficam na média),
    exceto selic_low, 4 p.p. abaixo. ff_const e both_const mantêm a média do Fed Funds."""
    months, s, ff = load_rates()
    if scenario == "selic_const":       # Selic fixa na média do período
        s = np.full_like(s, s.mean())
    elif scenario == "selic_smooth":     # mesma média, metade da amplitude
        s = s.mean() + 0.5 * (s - s.mean())
    elif scenario == "ff_const":         # juro americano fixo na média
        ff = np.full_like(ff, ff.mean())
    elif scenario == "both_const":
        s, ff = np.full_like(s, s.mean()), np.full_like(ff, ff.mean())
    elif scenario == "selic_low":        # Selic 4 p.p. abaixo em todo o período
        s = s - 0.04
    return months, s, ff


def waterfall(V, P, phi, participating):
    """Divide o valor V entre o investidor (preferência P, fração phi) e os comuns."""
    pref = np.minimum(V, P)
    if participating:
        inv = pref + phi * np.maximum(V - P, 0.0)
    else:
        inv = np.maximum(pref, phi * V)
    return inv, V - inv


def best_effort_vc(theta, opts, p):
    """opts: lista de (E_outros, N, subsídio, caixa, P, phi, mult_b). Devolve esforço e utilidade ótimos."""
    o = np.asarray(opts, float)
    E = EFFORT[None, :] + np.maximum(o[:, 0:1], 0.0)
    O = p["a"] * E + p["b"] * o[:, 6:7] * E ** p["beta"]
    V = p["m"] * O + o[:, 3:4]
    _, com = waterfall(V, o[:, 4:5], o[:, 5:6], p["participating"])
    income = (O + o[:, 2:3] + p["rho"] * com) / o[:, 1:2]
    U = income ** theta * (1 - EFFORT) ** (1 - theta)
    k = U.argmax(axis=1)
    return EFFORT[k], U[np.arange(len(k)), k]


def antidilution_factor(kind, last_post, V_pre, I):
    if kind == "ratchet":
        return last_post / V_pre
    if kind == "wa":  # broad-based weighted average: (A + C) / (A + B), A normalizado em 1
        return (1 + I / V_pre) / (1 + I / last_post)
    return 1.0


def simulate_vc(seed=0, observer=None, **kw):
    """observer(estado): chamado no fim de cada mês com o estado e os eventos do mês (só leitura).
    Não consome números aleatórios: com ou sem observer, a mesma semente dá a mesma trajetória."""
    p = {**BASE, **kw}
    A, a, b, beta = p["A"], p["a"], p["b"], p["beta"]
    rng = np.random.default_rng(seed)
    months, S, FF = rate_path(p["scenario"])
    # o aquecimento usa sempre os juros reais de jan/2019: todo cenário parte da mesma economia e só a
    # trajetória a partir de 2019 muda (senão o contrafactual mistura "trajetória" com "ponto de partida")
    _, S_real, FF_real = load_rates()
    s_ref, ff_ref = S_real[0], FF_real[0]
    S = np.r_[np.full(p["burn_in"], s_ref), S]
    FF = np.r_[np.full(p["burn_in"], ff_ref), FF]

    theta = rng.uniform(0, 1, A)
    nbrs = [rng.choice(np.delete(np.arange(A), i), p["friends"], replace=False) for i in range(A)]
    firm_of = np.arange(A)
    members = {i: {i} for i in range(A)}
    p["m"] = 1 / (S[0] + p["spread"])
    effort = np.array([best_effort_vc(theta[i], [(0, 1, 0, 0, 0, 0, 1)], p)[0][0] for i in range(A)])
    E_firm = {i: effort[i] for i in range(A)}
    U_last = np.zeros(A)
    vc = {}  # firma -> dict(cash, burn, P, phi, last_post, invested, cohort, rounds)
    exited = {}  # firma -> mês da saída (IPO/M&A), para o ganho que decai com gamma_half_life
    next_id = A

    ledger = []  # por firma investida: dict(cohort, invested, returned, nav, fate)
    ts = defaultdict(list)

    def vc_tuple(g):
        d = vc.get(g)
        return (d["burn"], d["cash"], d["P"], d["phi"], 1 + p["gamma"]) if d else (0.0, 0.0, 0.0, 0.0, bmult(g))

    def bmult(g):
        if g in vc:
            return 1 + p["gamma"]
        h = p["gamma_half_life"]
        return 1 + p["gamma"] * 0.5 ** ((t - exited[g]) / h) if h and g in exited else 1.0

    def close(g, fate, payout, common=0.0):
        d = vc.pop(g)
        d["rec"].update(returned=d["rec"]["returned"] + payout, fate=fate, common=common)

    for t in range(len(S)):
        r, p["m"] = S[t], 1 / (S[t] + p["spread"])
        ev = defaultdict(list)  # eventos do mês, para o observer
        for i in rng.integers(0, A, int(p["act"] * A)):
            f = firm_of[i]
            E_firm[f] -= effort[i]
            members[f].discard(i)
            cand = {firm_of[j] for j in nbrs[i]}
            opts = [(0.0, 1, 0.0, 0.0, 0.0, 0.0, 1.0)] + [(E_firm[g], len(members[g]) + 1, *vc_tuple(g)) for g in cand]
            keys = [None] + list(cand)
            e, U = best_effort_vc(theta[i], opts, p)
            k = int(U.argmax())
            if U_last[i] >= U[k]:  # members[f] ainda existe aqui (discard não apaga a firma)
                target, new_e = f, effort[i]
            else:
                target, new_e = keys[k], e[k]
            if target != f and not members[f]:
                ev["deaths"].append((f, f in vc))
                if f in vc:  # firma investida que esvaziou: liquidação
                    d = vc[f]
                    close(f, "morta", min(d["cash"], d["P"]))
                del members[f], E_firm[f]
                exited.pop(f, None)
            if target is None:
                target, next_id = next_id, next_id + 1
                members[target], E_firm[target] = set(), 0.0
                ev["births"].append(target)
            if target != f:
                ev["moves"].append((int(i), f, target))
            members[target].add(i)
            firm_of[i] = target
            effort[i] = new_e
            E_firm[target] += new_e

        # ---- fim do período: caixa, rodadas, saídas, utilidades ----
        O_of = {g: a * max(E, 0) + b * bmult(g) * max(E, 0) ** beta
                for g, E in E_firm.items()}
        for g, d in vc.items():
            d["cash"] = max(0.0, d["cash"] - d["burn"])
            if d["cash"] <= 1e-9 * d["burn"]:  # tolerância: I - T*(I/T) em ponto flutuante sobra ~1e-14
                d["cash"] = 0.0
                d["burn"] = 0.0  # sem caixa: corta a folha (demissões)

        B = p["B0"] * math.exp(-p["eta_selic"] * (r - s_ref) - p["eta_ff"] * (FF[t] - ff_ref))
        pi = p["kappa"] * max(0.0, B / p["B0"] - 1) if p["B0"] else 0.0
        budget, invested_t, n_down, n_refused, n_new = B, 0.0, 0, 0, 0
        f_, L = p["f"], p["L"]

        # follow-ons
        for g in sorted((g for g, d in vc.items() if d["cash"] < 3 * d["burn"] + 1e-9),
                        key=lambda g: -O_of[g]):
            d = vc[g]
            V_pre = p["m"] * O_of[g] * (1 + pi)
            if V_pre < p["follow_min"] * d["last_post"] or V_pre <= 0:
                continue
            I = f_ / (1 - f_) * V_pre
            phi_old = d["phi"]
            down = V_pre < d["last_post"]
            if down:
                phi_old = min(0.95, phi_old * antidilution_factor(p["antidilution"], d["last_post"], V_pre, I))
            phi_new = phi_old * (1 - f_) + f_
            if I > budget:  # sem dinheiro não há oferta, logo não há recusa (B-050)
                continue
            if 1 - phi_new < p["founder_floor"]:
                n_refused += 1
                ev["refused"].append(g)
                continue
            budget -= I
            invested_t += I
            n_down += down
            d.update(cash=d["cash"] + I, burn=I / p["T"], P=d["P"] + L * I, phi=phi_new,
                     last_post=V_pre + I)
            d["rec"]["invested"] += I
            ev["rounds"].append((g, I, "down" if down else "follow"))

        # novos investimentos
        if t >= 1:
            pool = [g for g in members if g not in vc and len(members[g]) >= p["s_min"]]
            for g in sorted(pool, key=lambda g: -O_of[g]):
                V_pre = p["m"] * O_of[g] * (1 + pi)
                I = f_ / (1 - f_) * V_pre
                if I > budget or I <= 0:
                    continue
                budget -= I
                invested_t += I
                n_new += 1
                rec = dict(cohort=t - p["burn_in"], invested=I, returned=0.0, nav=0.0, fate="viva",
                           common=0.0, entry_V=V_pre)
                ledger.append(rec)
                vc[g] = dict(cash=I, burn=I / p["T"], P=L * I, phi=f_, last_post=V_pre + I, rec=rec)
                exited.pop(g, None)
                ev["rounds"].append((g, I, "seed"))

        # saídas
        n_ipo = n_ma = 0
        for g in list(vc):
            d = vc[g]
            V = p["m"] * O_of[g] + d["cash"]
            ipo = r <= p["ipo_selic"] and V >= p["V_ipo"]
            ma = rng.random() < p["q_ma"]
            if ipo or ma:
                inv, com = waterfall(V, d["P"], d["phi"], p["participating"])
                close(g, "ipo" if ipo else "ma", inv, com)
                exited[g] = t
                ev["exits"].append((g, "ipo" if ipo else "ma", V))
                n_ipo += ipo
                n_ma += (not ipo)

        # utilidades do fim do período (ordem "furtado")
        n_overhang = 0
        for g, m_ in members.items():
            burn, cash, P, phi, _ = vc_tuple(g)
            O = O_of[g]
            _, com = waterfall(p["m"] * O + cash, P, phi, p["participating"])
            if g in vc and com <= 1e-9:
                n_overhang += 1
            inc = (O + burn + p["rho"] * com) / len(m_)
            for i in m_:
                U_last[i] = inc ** theta[i] * (1 - effort[i]) ** (1 - theta[i])

        if observer is not None:
            observer(dict(t=t - p["burn_in"], selic=r, ff=FF[t], budget=B, premium=pi, invested=invested_t,
                          m=p["m"], participating=p["participating"], theta=theta, effort=effort,
                          firm_of=firm_of, members=members, O=O_of, vc=vc, ev=ev))

        if t >= p["burn_in"] - 24:  # guarda a partir de 2 anos antes de jan/2019
            sizes = np.fromiter((len(m_) for m_ in members.values()), int)
            ts["t"].append(t - p["burn_in"])
            ts["selic"].append(r)
            ts["ff"].append(FF[t])
            ts["budget"].append(B)
            ts["invested"].append(invested_t)
            ts["new_deals"].append(n_new)
            ts["down_rounds"].append(n_down)
            ts["refused"].append(n_refused)
            ts["ipo"].append(n_ipo)
            ts["ma"].append(n_ma)
            ts["backed"].append(len(vc))
            ts["overhang"].append(n_overhang)
            ts["firms"].append(len(members))
            ts["scaleups"].append(int((sizes >= 20).sum()))
            ts["max_size"].append(int(sizes.max()))
            ts["output"].append(sum(O_of.values()))
            ts["utility"].append(float(U_last.mean()))

    for g, d in vc.items():  # marcação a mercado no fim
        inv, com = waterfall(p["m"] * O_of.get(g, 0.0) + d["cash"], d["P"], d["phi"], p["participating"])
        d["rec"].update(nav=inv, common=com)
    return {k: np.array(v) for k, v in ts.items()}, ledger


def summarize(ts, ledger, from_t=0, to_t=10**9):
    """Métricas para from_t <= t < to_t (t = 0 é jan/2019) e das firmas investidas nessa janela."""
    w = (ts["t"] >= from_t) & (ts["t"] < to_t)
    cohort = [x for x in ledger if from_t <= x["cohort"] < to_t]
    inv = sum(x["invested"] for x in cohort)
    ret = sum(x["returned"] for x in cohort)
    nav = sum(x["nav"] for x in cohort)
    n = len(cohort)
    mean = lambda k: ts[k][w].mean() if w.any() else np.nan
    return dict(
        tvpi=(ret + nav) / inv if inv else np.nan,
        dpi=ret / inv if inv else np.nan,
        invested=inv,
        deals=n,
        death_rate=sum(x["fate"] == "morta" for x in cohort) / n if n else np.nan,
        exit_rate=sum(x["fate"] in ("ipo", "ma") for x in cohort) / n if n else np.nan,
        scaleups=mean("scaleups"),
        output=mean("output"),
        utility=mean("utility"),
        # quanto os comuns (fundadores e equipe) levam por unidade de valor na entrada
        common_mult=sum(x["common"] for x in cohort) / max(sum(x["entry_V"] for x in cohort), 1e-9),
        overhang_share=(ts["overhang"][w].sum() / max(ts["backed"][w].sum(), 1)),
        down_rounds=ts["down_rounds"][w].sum(),
        refused=ts["refused"][w].sum(),
    )


def check():
    # 1) Sem fundos (B0 = 0) e com rho = 0 não há livro do fundo. NÃO reproduz o Axtell "furtado" de
    # axtell_firms.py (tamanho médio 3,5): aqui dá 2,81, porque as utilidades são recalculadas a cada
    # 40 ativações (4% ao mês) em vez de 1.000. Com act=1.0 dá 3,53 (B-018). A faixa só pega regressões.
    ts, ledger = simulate_vc(seed=1, B0=0.0, rho=0.0, burn_in=1500)
    mean_size = 1000 / ts["firms"].mean()
    assert not ledger and 2.6 < mean_size < 3.0, mean_size
    # 2) Cascata de pagamentos: 1x não participativa, V abaixo da preferência -> comuns zerados.
    inv, com = waterfall(np.array([50.0, 300.0]), 100.0, 0.2, False)
    assert np.allclose(inv, [50, 100]) and np.allclose(com, [0, 200])
    inv, com = waterfall(np.array([300.0]), 100.0, 0.2, True)
    assert np.allclose(inv, [140]) and np.allclose(com, [160])
    # 3) Antidiluição: ratchet >= weighted average >= nenhuma num down round.
    r_, w_ = antidilution_factor("ratchet", 100, 50, 20), antidilution_factor("wa", 100, 50, 20)
    assert r_ == 2.0 and 1.0 < w_ < r_, (r_, w_)
    # 4) Com fundos: há investimentos e o livro fecha (nada negativo).
    ts, ledger = simulate_vc(seed=1, burn_in=1500)
    assert ledger and all(x["invested"] > 0 and x["returned"] >= 0 for x in ledger)
    print(f"ok: sem VC tamanho médio={mean_size:.2f}; com VC {len(ledger)} firmas investidas, "
          f"{ts['down_rounds'].sum()} down rounds, {ts['ipo'].sum()} IPOs")


if __name__ == "__main__":
    check()
