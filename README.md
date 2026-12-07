# Formação de firmas, capital de risco e juros: Axtell (1999) aplicado ao Brasil

Código do TCC (Ciência da Computação, IC/UFRJ). Primeiro replica o modelo baseado em agentes de
formação endógena de firmas de Axtell (1999, Santa Fe Institute). Depois o estende com fundos de
venture capital, cláusulas de term sheet e a trajetória real da Selic e do juro americano
(2019 a 2026).

## Estrutura

| Arquivo | O que faz |
|---|---|
| `axtell_firms.py` | Replicação de Axtell (1999). `--schedule literal` (texto do artigo) ou `furtado` (ordem de atualização da replicação do IPEA). `--check` confere números analíticos do artigo; `--replicate` gera `resultados_replicacao.csv` (~30 min) |
| `axtell_vc.py` | Extensão: fundos, rodadas, preferência de liquidação, antidiluição, piso do fundador, IPO/M&A, Selic e Fed Funds reais. `python axtell_vc.py` roda os testes |
| `experimentos_vc.py` | Experimentos E1 (cláusulas), E2 (juros contrafactuais), E3 (estratégia do fundo), E4 e E5 (robustez), em paralelo, com várias sementes → `resultados_vc.csv` |
| `analise_vc.py` | Diferenças pareadas por semente contra a referência de cada experimento → `analise_vc.md` |
| `RESULTADOS.md` | **Conclusões**: qual cláusula, qual indicador, qual estratégia de fundo, limites |
| `viz3d.py` | Visualizador 3D ao vivo (Rerun): a "cidade das firmas", com agentes em órbita, aportes, liquidez e Selic como fatores visuais |
| `viz_experimentos.py` | Figuras 3D interativas dos experimentos (Plotly) → `figuras/experimentos_3d.html` |
| `figuras_vc.py` | Validação: ciclo de VC do modelo x Dealroom (também grava `figuras/vc_ciclo_anual.csv`) |
| `calibracao_gamma.py` | Calibra γ (smart money) pelo crescimento de firmas com VC x pareadas sem VC de Puri e Zarutskie (2012) |
| `figuras_deck.py` | Gráficos da apresentação, com IC de 95% pareado → `figuras/deck/*.png` (rodar depois de `figuras_vc.py`) |
| `test_determinismo.py` | Garante que visualizar não altera a simulação |
| `resultados_replicacao.csv` | Replicação: 5 sementes x 2 ordens de atualização |

Os dados ficam em `../Dados`: Selic meta (BCB, série 432), Fed Funds (FRED) e os dados suplementares de Tang e Javeed (2023).

## Como rodar

```powershell
pip install -r requirements.txt
```

```powershell
python axtell_vc.py
```

```powershell
python experimentos_vc.py E1 E2 E3 E4 E5a E5b --seeds 12
```

```powershell
python analise_vc.py --md analise_vc.md
```

```powershell
python figuras_vc.py
```

```powershell
python viz_experimentos.py
```

```powershell
python viz3d.py --compare real selic_const
```

```powershell
python viz3d.py --set antidilution=ratchet L=2 --save ratchet.rrd
```

O visualizador reexecuta a simulação com a mesma semente e configuração dos experimentos, ao vivo.
Um `.rrd` gravado abre com `python -m rerun arquivo.rrd`. O Rerun envia estatísticas anônimas de
uso do visualizador (não os dados). Para desligar: `python -m rerun analytics disable`.

## Versões

* Cada linha de `resultados_vc.csv` gerada a partir de agora traz a coluna `commit` (o código que a
  produziu; `-sujo` se havia `.py` não commitado). `experimentos_vc.py` se recusa a acrescentar linhas
  a um CSV de outra versão do cabeçalho, e `analise_vc.py` avisa se o CSV mistura commits.
* Tags marcam os estados citados no texto. `resultados-v1` é o código que gerou o `resultados_vc.csv`
  atual (antes das correções da banca; ver `banca/PENDENCIAS.md`). Ao rerodar, grave em um CSV novo
  e crie a tag seguinte: `git tag resultados-v2`.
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
* **Valor da firma.** Múltiplo de Gordon `m = 1/(Selic + 4%)`.
* **Smart money.** Uma firma investida produz com `b·(1+γ)`, γ = 3. Calibrado por um alvo externo:
  em Puri e Zarutskie (2012, Tabela IV), firmas com VC crescem 2,87 vezes mais que firmas pareadas sem
  VC em 5 anos (`python calibracao_gamma.py --seeds 12`: γ = 1 dá 1,73 ± 0,25; γ = 2 dá 3,73 ± 0,85;
  γ = 3 dá 3,17 ± 0,67). Antes γ = 1 era calibrado pelo TVPI (~1,8x), o resultado estudado, o que era
  circular. Com γ = 3 o TVPI do cenário real sobe para ~3,8x (4 sementes): acima dos retornos da
  literatura, ver B-039.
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
* **Validação.** Correlação de 0,86 (log) entre o investido por ano no modelo e na Dealroom
  (`figuras/vc_ciclo_real_x_modelo.png`). É parcialmente circular, porque a oferta foi estimada
  com os mesmos dados.
* **O que ainda não é brasileiro.** Agentes e firmas usam os parâmetros genéricos de Axtell.
  O próximo passo é calibrar com a RAIS (distribuição de tamanho e fluxos de trabalhadores).

## Limites

Modelo estilizado: as conclusões valem como **comparações entre cenários**, não como previsões de
nível. 1.000 agentes não geram firmas do tamanho das reais. Os resultados sobre cláusulas dependem do
canal de incentivo `rho` (testado em E4).
