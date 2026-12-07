"""Replicação do modelo de formação endógena de firmas de Axtell (1999).

Axtell, R. "The Emergence of Firms in a Population of Agents: Local Increasing
Returns, Unstable Nash Equilibria, and Power Law Size Distributions".
Brookings Institution / Santa Fe Institute WP 99-03-019.

Caso base (Tabela 2 do artigo):
  A = 1000 agentes, theta ~ U[0,1], O(E) = a*E + b*E**beta com a = b = 1, beta = 2,
  produção dividida em partes iguais, 2 amigos fixos por agente, ativação aleatória
  (1 período = A ativações), todos começam sozinhos.
Utilidade (eq. 3): U = (O/N)**theta * (1 - e)**(1 - theta).
Ao ser ativado, o agente escolhe o esforço ótimo e a maior utilidade entre:
ficar na firma atual, abrir uma firma sozinho ou entrar na firma de um amigo.

Uso:
  (da raiz do repositório)
  python -m modelo.axtell_firms --check          # confere com números do artigo
  python -m modelo.axtell_firms --periods 2000   # simula e gera o gráfico log-log
  python -m modelo.axtell_firms --schedule furtado  # ordem de atualização de Furtado et al.
  python -m modelo.axtell_firms --replicate      # 5 sementes x 2 ordens -> resultados/resultados_replicacao.csv
"""
import argparse

import numpy as np

# ponytail: line search em grade de passo 0.001 (o artigo também usa line search, nota 31);
# refinar a grade se precisar de e* com mais casas.
EFFORT = np.linspace(0, 1, 1001)


def best_effort(theta, E_other, N, a=1.0, b=1.0, beta=2.0):
    """Esforço ótimo e utilidade correspondente para cada opção (E_other[k], N[k])."""
    # max(0, .): a soma incremental de esforços pode ficar em -1e-17, e O**theta viraria NaN
    E = EFFORT[None, :] + np.maximum(np.asarray(E_other, float), 0.0)[:, None]
    O = a * E + b * E**beta
    U = (O / np.asarray(N, float)[:, None]) ** theta * (1 - EFFORT) ** (1 - theta)
    k = U.argmax(axis=1)
    return EFFORT[k], U[np.arange(len(k)), k]


def simulate(A=1000, periods=1000, burn_in=200, a=1.0, b=1.0, beta=2.0, friends=2, seed=0,
             schedule="literal"):
    """schedule:
    literal -- leitura literal de Axtell (1999): ao ser ativado, o agente reotimiza o esforço
               na firma atual e compara com abrir firma e com as firmas dos amigos, tudo com o
               estado corrente.
    furtado -- ordem de atualização da replicação de Furtado et al. (IPEA, CoMSES 4948): "ficar"
               mantém o esforço antigo e vale a utilidade calculada no fim do período anterior;
               produção e utilidades só são recalculadas no fim de cada período.
    """
    assert schedule in ("literal", "furtado")
    rng = np.random.default_rng(seed)
    theta = rng.uniform(0, 1, A)
    nbrs = [rng.choice(np.delete(np.arange(A), i), friends, replace=False) for i in range(A)]

    firm_of = np.arange(A)
    members = {i: {i} for i in range(A)}
    effort = np.array([best_effort(theta[i], [0.0], [1], a, b, beta)[0][0] for i in range(A)])
    E_firm = {i: effort[i] for i in range(A)}
    U_last = (a * effort + b * effort**beta) ** theta * (1 - effort) ** (1 - theta)
    next_id = A

    size_counts = np.zeros(A + 1, dtype=np.int64)
    outputs = []
    for t in range(periods):
        for i in rng.integers(0, A, A):  # ativação aleatória: A ativações por período
            f = firm_of[i]
            E_firm[f] -= effort[i]
            members[f].discard(i)
            opts = [(None, 0.0, 1)] + [(g, E_firm[g], len(members[g]) + 1) for g in {firm_of[j] for j in nbrs[i]}]
            if schedule == "literal":
                opts.insert(0, (f, E_firm[f], len(members[f]) + 1))  # ficar, reotimizando
            e, U = best_effort(theta[i], [o[1] for o in opts], [o[2] for o in opts], a, b, beta)
            k = int(U.argmax())  # empate fica com a primeira opção
            if schedule == "furtado" and U_last[i] >= U[k]:
                target, new_e = f, effort[i]  # fica, sem reotimizar
            else:
                target, new_e = opts[k][0], e[k]

            if target != f and not members[f]:
                del members[f], E_firm[f]
            if target is None:
                target, next_id = next_id, next_id + 1
                members[target], E_firm[target] = set(), 0.0
            members[target].add(i)
            firm_of[i] = target
            effort[i] = new_e
            E_firm[target] += new_e

        if schedule == "furtado":  # fim do período: recalcula produção e utilidades
            for g, m in members.items():
                E = max(E_firm[g], 0.0)
                for i in m:
                    U_last[i] = ((a * E + b * E**beta) / len(m)) ** theta[i] * (1 - effort[i]) ** (1 - theta[i])

        if t >= burn_in:
            # ponytail: agrega todo período (amostras correlacionadas); o artigo espaça as
            # amostras por mais que a vida máxima das firmas. Espaçar se for testar significância.
            sizes = np.fromiter((len(m) for m in members.values()), int)
            size_counts += np.bincount(sizes, minlength=A + 1)
            outputs.extend(a * E + b * E**beta for E in E_firm.values())
    return size_counts, np.array(outputs)


def fit_power_law(size_counts, min_freq=1e-5):
    """OLS de log p(s) em log s, sem s = 1 e sem frequências < 1e-5 (como no artigo)."""
    p = size_counts / size_counts.sum()
    s = np.arange(len(p))
    keep = (s > 1) & (p >= min_freq)
    slope, _ = np.polyfit(np.log(s[keep]), np.log(p[keep]), 1)
    return slope


def check():
    # Firma de um agente com theta = 0.7, a = b = 1: utilidade 0.799 (artigo, p. 23).
    _, U = best_effort(0.7, [0.0], [1])
    assert abs(U[0] - 0.799) < 1e-3, U
    # Dois agentes com theta = 0.5: equilíbrio de Nash e* = 0.4215, U = 0.6704 (p. 12).
    e1 = e2 = 0.0
    for _ in range(200):
        e1 = best_effort(0.5, [e2], [2])[0][0]
        e2 = best_effort(0.5, [e1], [2])[0][0]
    U = best_effort(0.5, [e2], [2])[1][0]
    assert abs(e1 - 0.4215) < 2e-3 and abs(U - 0.6704) < 1e-3, (e1, U)
    # Simulação curta: tamanho médio de firma perto de 4 (artigo, p. 40).
    counts, _ = simulate(periods=150, burn_in=50, seed=1)
    mean = (np.arange(len(counts)) * counts).sum() / counts.sum()
    assert 2.5 < mean < 6, mean
    counts, _ = simulate(periods=150, burn_in=50, seed=1, schedule="furtado")
    mean_f = (np.arange(len(counts)) * counts).sum() / counts.sum()
    assert 2.5 < mean_f < 6, mean_f
    print(f"ok: U_sozinho=0.799, Nash e*={e1:.4f} U={U:.4f}, tamanho médio literal={mean:.2f} furtado={mean_f:.2f}")


def replicate(out="resultados/resultados_replicacao.csv", seeds=range(1, 6), periods=1000, burn_in=200):
    import csv
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["schedule", "seed", "tamanho_medio", "producao_media", "expoente_ps", "n_firmas", "maior_firma"])
        for sch in ("furtado", "literal"):
            for seed in seeds:
                counts, outputs = simulate(periods=periods, burn_in=burn_in, seed=seed, schedule=sch)
                s = np.arange(len(counts))
                w.writerow([sch, seed, round((s * counts).sum() / counts.sum(), 2), round(outputs.mean(), 2),
                            round(fit_power_law(counts), 2), float(round(counts.sum() / (periods - burn_in))),
                            float(s[counts > 0].max())])
                fh.flush()
    print(f"tabela: {out}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--replicate", action="store_true", help="gera resultados/resultados_replicacao.csv")
    ap.add_argument("--agents", type=int, default=1000)
    ap.add_argument("--periods", type=int, default=1000)
    ap.add_argument("--burn-in", type=int, default=200)
    ap.add_argument("--beta", type=float, default=2.0)
    ap.add_argument("--b", type=float, default=1.0)
    ap.add_argument("--friends", type=int, default=2)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--schedule", choices=["literal", "furtado"], default="literal")
    ap.add_argument("--plot", default="figuras/axtell_tamanho_firmas.png")
    args = ap.parse_args()
    if args.check:
        return check()
    if args.replicate:
        return replicate()

    counts, outputs = simulate(args.agents, args.periods, args.burn_in, b=args.b,
                               beta=args.beta, friends=args.friends, seed=args.seed,
                               schedule=args.schedule)
    s = np.arange(len(counts))
    slope = fit_power_law(counts)
    print(f"tamanho médio da firma: {(s * counts).sum() / counts.sum():.2f}  (artigo: ~4)")
    print(f"produção média por firma: {outputs.mean():.2f}  (artigo: 8.88)")
    print(f"expoente de p(s): {slope:.2f}  (artigo: -2.28; EUA 1955: -2.23)")
    print(f"número médio de firmas: {counts.sum() / (args.periods - args.burn_in):.0f}  (artigo: 200-250)")
    print(f"maior firma observada: {s[counts > 0].max()}")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    p = counts / counts.sum()
    keep = p > 0
    plt.loglog(s[keep], p[keep], "o", ms=3, label="simulação")
    plt.loglog(s[2:], p[2] * (s[2:] / 2.0) ** slope, "-", label=f"ajuste OLS: s^{slope:.2f}")
    plt.xlabel("tamanho da firma (agentes)")
    plt.ylabel("frequência")
    plt.title("Distribuição de tamanho das firmas (Axtell 1999, caso base)")
    plt.legend()
    plt.savefig(args.plot, dpi=150, bbox_inches="tight")
    print(f"gráfico: {args.plot}")


if __name__ == "__main__":
    main()
