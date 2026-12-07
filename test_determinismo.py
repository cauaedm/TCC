"""Garante que observar a simulação (viz3d) não muda a simulação.

Roda a mesma semente sem observer e com o CityObserver completo (sem visualizador: rerun desligado)
e exige séries e livro do fundo idênticos. Uso: python test_determinismo.py
"""
import numpy as np
import rerun as rr

from axtell_vc import simulate_vc
from viz3d import CityObserver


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


if __name__ == "__main__":
    test_observer_nao_altera_trajetoria()
