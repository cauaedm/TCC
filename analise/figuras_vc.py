"""Validação e figuras do cenário real (Selic e Fed Funds de jan/2019 a nov/2026).

Compara o VC investido por ano no modelo com a Dealroom (US$ bi, notas do TCC), as duas
séries normalizadas por 2019. A oferta de capital do modelo usa coeficientes estimados com esses
mesmos dados, então só a forma da resposta é teste: a magnitude não é independente.
Uso: python -m analise.figuras_vc [--seeds 12]
"""
import argparse
import os
from multiprocessing import Pool

import numpy as np

from modelo.axtell_vc import simulate_vc

DEALROOM = {2019: 2.6, 2020: 3.4, 2021: 10.0, 2022: 4.4, 2023: 1.7, 2024: 1.7, 2025: 2.0}


def run(seed):
    ts, _ = simulate_vc(seed=seed)
    return ts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=12)
    args = ap.parse_args()
    with Pool(os.cpu_count()) as pool:
        runs = pool.map(run, range(1, args.seeds + 1))
    years = list(DEALROOM)
    yr = runs[0]["t"] // 12 + 2019

    def annual(k, agg=np.sum):
        return np.array([[agg(ts[k][yr == y]) for y in years] for ts in runs])

    inv = annual("invested")
    inv_n = inv / inv[:, :1]
    real = np.array([DEALROOM[y] for y in years]) / DEALROOM[2019]
    over = annual("overhang", np.mean) / np.maximum(annual("backed", np.mean), 1)
    print("ano   real/2019  modelo/2019 (média ± ep)  overhang  down  recusas  scaleups")
    for j, y in enumerate(years):
        print(f"{y}  {real[j]:9.2f}  {inv_n[:, j].mean():8.2f} ± {inv_n[:, j].std(ddof=1)/np.sqrt(len(runs)):.2f}"
              f"  {over[:, j].mean():8.2f}  {annual('down_rounds')[:, j].mean():4.1f}"
              f"  {annual('refused')[:, j].mean():7.1f}  {annual('scaleups', np.mean)[:, j].mean():8.1f}")
    print(f"correlação log(real) x log(modelo): {np.corrcoef(np.log(real), np.log(inv_n.mean(0)))[0, 1]:.2f}")
    os.makedirs("figuras", exist_ok=True)
    se = lambda x: x.std(0, ddof=1) / np.sqrt(len(runs))
    np.savetxt(os.path.join("figuras", "vc_ciclo_anual.csv"),
               np.c_[years, real, inv_n.mean(0), se(inv_n), over.mean(0), se(over)], delimiter=",",
               header="ano,real_2019,modelo_2019,modelo_ep,overhang,overhang_ep", comments="", fmt="%.4f")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    ax[0].plot(years, real, "o-", color="black", label="Dealroom (real)")
    ax[0].errorbar(years, inv_n.mean(0), yerr=inv_n.std(0, ddof=1), fmt="s--", color="tab:blue",
                   label="modelo (±1 dp entre sementes)")
    ax[0].set_ylabel("VC investido no ano / 2019")
    ax[0].set_title("Ciclo de VC: real x modelo")
    ax[0].legend()
    ax[1].plot(years, over.mean(0), "o-", color="tab:red")
    ax[1].set_ylabel("fração das firmas investidas com comuns = 0")
    ax[1].set_title("Firmas com preferências acima do valor")
    for a in ax:
        a.grid(alpha=0.3)
    fig.tight_layout()
    os.makedirs("figuras", exist_ok=True)
    fig.savefig(os.path.join("figuras", "vc_ciclo_real_x_modelo.png"), dpi=150)
    print("figura: figuras/vc_ciclo_real_x_modelo.png")


if __name__ == "__main__":
    main()
