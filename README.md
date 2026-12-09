# Formação de firmas, capital de risco e juros: Axtell (1999) aplicado ao Brasil

Código do TCC (Ciência da Computação, IC/UFRJ). Primeiro replica o modelo baseado em agentes de
formação endógena de firmas de Axtell (1999, Santa Fe Institute). Depois o estende com fundos de
venture capital, cláusulas de term sheet e a trajetória real da Selic e do juro americano
(2019 a 2026).

## Estrutura

```
modelo/       o modelo (só simulação, sem E/S além dos juros)
  axtell_firms.py        replicação de Axtell (1999)
  axtell_vc.py           extensão: fundos, rodadas, cláusulas, IPO/M&A, Selic e Fed Funds reais
analise/      tudo que roda o modelo e produz números ou figuras
  experimentos_vc.py     E1 a E5, várias sementes, em paralelo -> resultados/resultados_vc.csv
  analise_vc.py          diferenças pareadas por semente -> resultados/analise_vc.md
  calibracao_gamma.py    calibra γ pelo crescimento de Puri e Zarutskie (2012)
  figuras_vc.py          ciclo de VC do modelo x Dealroom -> figuras/
  figuras_deck.py        gráficos da apresentação -> figuras/deck/ (depois de figuras_vc)
  viz_experimentos.py    figuras 3D interativas (Plotly) -> figuras/experimentos_3d.html
  viz3d.py               visualizador 3D ao vivo (Rerun), a "cidade das firmas"
testes/       test_determinismo.py: visualizar não altera a simulação; cenários do E2 partem da mesma economia
resultados/   saídas da versão atual (CSV com o commit em cada linha); versões antigas em resultados/vN/
figuras/      figuras geradas
banca/        relatórios diários da banca e PENDENCIAS.md
RESULTADOS.md conclusões    REFERENCIAS.md  fonte de cada decisão do modelo
```

| Arquivo | O que faz |
|---|---|
| `modelo/axtell_firms.py` | Replicação de Axtell (1999). `--schedule literal` (texto do artigo) ou `furtado` (ordem de atualização da replicação do IPEA). `--check` confere números analíticos do artigo; `--replicate` gera `resultados/resultados_replicacao.csv` (~30 min) |
| `modelo/axtell_vc.py` | Extensão: fundos, rodadas, preferência de liquidação, antidiluição, piso do fundador, IPO/M&A, Selic e Fed Funds reais. Rodar o módulo executa os testes |
| `analise/experimentos_vc.py` | Experimentos E1 (cláusulas), E2 (juros contrafactuais), E3 (estratégia do fundo), E4 e E5 (robustez) |
| `analise/analise_vc.py` | Diferenças pareadas por semente contra a referência de cada experimento, com Benjamini-Hochberg |

Os dados ficam fora do repositório, em `../Dados` (Selic meta do BCB, série 432; Fed Funds do FRED;
dados suplementares de Tang e Javeed, 2023). Outro lugar: variável de ambiente `TCC_DADOS`.

## Como rodar

Tudo a partir da raiz do repositório, como módulo (`python -m pasta.arquivo`).

```powershell
pip install -r requirements.txt
```

```powershell
python -m modelo.axtell_vc
```

```powershell
python -m modelo.axtell_firms --check
```

```powershell
python -m testes.test_determinismo
```

```powershell
python -m analise.experimentos_vc E1 E2 E3 E4 E5a E5b --seeds 12
```

```powershell
python -m analise.analise_vc --md resultados/analise_vc.md
```

```powershell
python -m analise.calibracao_gamma --seeds 12
```

```powershell
python -m analise.figuras_vc
```

```powershell
python -m analise.figuras_deck
```

```powershell
python -m analise.viz_experimentos
```

```powershell
python -m analise.viz3d --compare real selic_const
```

```powershell
python -m analise.viz3d --set antidilution=ratchet L=2 --save ratchet.rrd
```

O visualizador reexecuta a simulação com a mesma semente e configuração dos experimentos, ao vivo.
Um `.rrd` gravado abre com `python -m rerun arquivo.rrd`. O Rerun envia estatísticas anônimas de
uso do visualizador (não os dados). Para desligar: `python -m rerun analytics disable`.

## Versões

* `resultados/` guarda a versão atual. Cada linha de `resultados/resultados_vc.csv` traz a coluna
  `commit` (o código que a produziu; `-sujo` se havia `.py` não commitado). `experimentos_vc` se recusa
  a acrescentar linhas a um CSV de outro cabeçalho, e `analise_vc` avisa se o CSV mistura commits.
* Versões antigas ficam em `resultados/vN/`, e a tag git `resultados-vN` marca o código que as gerou.
  `resultados/v1/` (tag `resultados-v1`) é a versão antes das correções da banca. Ao rerodar: mover os
  arquivos atuais para `resultados/vN/`, rodar e criar a tag `resultados-vN+1`.
* `requirements.txt` fixa as versões exatas usadas (Python 3.13).

## Decisões de modelagem e calibração

Cada decisão e a fonte que a sustenta, ou a falta dela, estão em [`REFERENCIAS.md`](REFERENCIAS.md).

* **Ordem de atualização.** O texto de Axtell (1999) não especifica quando o estado das firmas é
  atualizado. A leitura literal dá expoente −2,88 ± 0,21. A ordem de Furtado et al. (IPEA) dá
  −2,38 ± 0,22, contra −2,28 no artigo. A extensão usa a de Furtado. O ± é o desvio-padrão entre
  5 sementes (`resultados_replicacao.csv`); o erro padrão da média é 0,10, então −2,28 fica a 1 ep.
  Outras estatísticas da ordem de Furtado também divergem do artigo e não estão explicadas: tamanho
  médio 3,5 (artigo ~4), produção média por firma 3,0 (artigo 8,88) e ~290 firmas (artigo 200–250).
* **Tempo.** 1 período = 1 mês, 4% dos agentes ativados por mês (Axtell 2013). No caso base de 1999,
  uma firma com 10+ agentes vive ~7 períodos, curto demais para ciclos de VC.
* **Oferta de capital.** `log(VC Brasil) = 1,29 − 0,049·Selic − 0,334·FedFunds + 0,226·t`
  (Dealroom, BCB e FRED, 2017 a 2025, n = 9, R² = 0,79). Frágil, mas é o que os dados públicos permitem.
  O modelo usa só as semi-elasticidades dos juros: a tendência (+0,226/ano) fica de fora de B(t).
* **Valor da firma.** Múltiplo de Gordon `m = 1/(Selic + 4%)`. **Aviso (B-048, 2026-12-09):** a
  taxa é anual e a produção `O` é mensal, então `V = m·O` vale ~9,5 meses de produção (Selic 6,5%),
  não 9,5 anos como no Gordon com fluxo anual (seria `12·m`). Com isso o aporte é ~2,4 meses de
  produção e o caixa queimado em 18 meses soma ~13% à renda da firma; com `12·m` seriam ~160%. `B0`,
  `V_ipo` e `rho` foram fixados nessa escala. Decisão do autor: declarar `m` como "meses de produção"
  (sem Gordon) ou usar `12·m` e reescalar os três.
* **Smart money.** Uma firma investida produz com `b·(1+γ)`, γ = 3. Calibrado por um alvo externo:
  em Puri e Zarutskie (2012, Tabela IV), firmas com VC crescem 2,87 vezes mais que firmas pareadas sem
  VC em 5 anos (`python -m analise.calibracao_gamma --seeds 12`: γ = 1 dá 1,73 ± 0,25; γ = 2 dá 3,73 ± 0,85;
  γ = 3 dá 3,17 ± 0,67). Antes γ = 1 era calibrado pelo TVPI (~1,8x), o resultado estudado, o que era
  circular. Com γ = 3 o TVPI do cenário real sobe para 3,7x (v2, 12 sementes): acima dos retornos da
  literatura, ver B-039. **Aviso (B-041, 2026-12-08):** esses números contavam firmas com VC que já
  tinham saído (IPO/M&A) antes dos 5 anos, ~75% dos pares. Sem elas (4 sementes, ~20 pares): γ = 1 dá
  1,04 ± 0,23; γ = 2 dá 1,88 ± 0,73; γ = 3 dá 5,72 ± 2,94. A calibração precisa ser rerodada com mais
  sementes antes de manter γ = 3.
* **Mesma economia inicial.** O burn-in usa sempre os juros de jan/2019, em todo cenário. Só a
  trajetória posterior muda, então as diferenças entre cenários não vêm de economias iniciais distintas.
  Isso vale para E2 e para `kappa` (no burn-in não há prêmio). Cláusulas (E1), tamanho do cheque `f`
  (E3), piso do fundador e `rho` (E4) valem desde o primeiro mês do burn-in: cada configuração chega a
  jan/2019 com outra economia (semente 3: 253 firmas com `wa`, 234 com `ratchet`). Nesses
  experimentos a semente só iguala θ e a rede de amigos; o que se compara são regimes de longo prazo,
  e o pareamento quase não reduz a variância. Testado em `test_determinismo.py`.
* **Ganho pós-saída.** `gamma_half_life` (meses) faz o ganho do VC decair após IPO/M&A em vez de
  sumir. O padrão 0 (some na saída) é o usado nos resultados. E5 mostra que a conclusão sobre o IPO
  não depende disso.
* **Validação.** Correlação de 0,84 (log; 0,86 na v1) entre o investido por ano no modelo e na Dealroom
  (`figuras/vc_ciclo_real_x_modelo.png`). É parcialmente circular, porque a oferta foi estimada
  com os mesmos dados.
* **O que ainda não é brasileiro.** Agentes e firmas usam os parâmetros genéricos de Axtell.
  O próximo passo é calibrar com a RAIS (distribuição de tamanho e fluxos de trabalhadores).

## Limites

Modelo estilizado: as conclusões valem como **comparações entre cenários**, não como previsões de
nível. 1.000 agentes não geram firmas do tamanho das reais. Os resultados sobre cláusulas dependem do
canal de incentivo `rho` (testado em E4).
