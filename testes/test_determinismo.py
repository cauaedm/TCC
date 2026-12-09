"""Garante que observar a simulação (viz3d) não muda a simulação.

Roda a mesma semente sem observer e com o CityObserver completo (sem visualizador: rerun desligado)
e exige séries e livro do fundo idênticos. Uso: python -m testes.test_determinismo
"""
import numpy as np
import rerun as rr

from analise.viz3d import CityObserver
from modelo.axtell_vc import simulate_vc


def test_observer_nao_altera_trajetoria():
    kw = dict(seed=7, burn_in=300)
    ts0, led0 = simulate_vc(**kw)
    rr.init("teste_determinismo", spawn=False)
    rr.memory_recording()  # grava na memória: exercita todo o código de log sem abrir o visualizador
    ts1, led1 = simulate_vc(observer=CityObserver("teste", start=-24), **kw)
    for k in ts0:
        assert np.array_equal(ts0[k], ts1[k]), k
    assert led0 == led1
    print(f"ok: {len(ts0['t'])} meses e {len(led0)} firmas investidas idênticos com e sem observer")


def test_cenarios_compartilham_burn_in():
    """README, "Mesma economia inicial": cenários de juros (E2) e kappa só divergem a partir de jan/2019.
    Cláusulas, f, piso e rho mudam o burn-in (B-027): o teste também fixa isso, para não virar surpresa."""
    kw = dict(seed=3, burn_in=300)
    ts0, _ = simulate_vc(**kw)
    pre = ts0["t"] < 0
    same = lambda ts: all(np.array_equal(ts0[k][pre], ts[k][pre]) for k in ts0)
    for cfg in (dict(scenario="selic_const"), dict(scenario="selic_low"), dict(ipo_selic=1.0), dict(kappa=3.0)):
        assert same(simulate_vc(**kw, **cfg)[0]), cfg
    assert not same(simulate_vc(**kw, antidilution="ratchet")[0])
    # B-049: janela sempre fechada (E2c) fecha também no burn-in (Selic 6,5% <= 7%): outra economia
    assert not same(simulate_vc(**kw, ipo_selic=-1.0)[0])
    print("ok: E2 e kappa partem da mesma economia; cláusulas e E2c mudam o burn-in")


if __name__ == "__main__":
    test_observer_nao_altera_trajetoria()
    test_cenarios_compartilham_burn_in()
