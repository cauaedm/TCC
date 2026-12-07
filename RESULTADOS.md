# O que mata o empreendedor, o que o governo deve olhar e o que é melhor para os fundos

Resultados do modelo de Axtell (1999) estendido com capital de risco, cláusulas de term sheet e
juros reais (Selic e Fed Funds, jan/2019 a nov/2026). 456 simulações + 48 de robustez (504 linhas em `resultados/v1/resultados_vc.csv`), 12 sementes
por configuração, diferenças pareadas por semente. Números entre parênteses são t (com 12 sementes, |t| > 2,2 ~ 5%; o * de `analise_vc.md` usa o p de cada célula).
Tabelas completas: `resultados/v1/analise_vc.md`. Dados brutos: `resultados/v1/resultados_vc.csv`.

> **Aviso da banca (2026-12-07).** Conclusões ainda não revistas; ver `banca/PENDENCIAS.md`.
> (1) Com correção de Benjamini-Hochberg (FDR 5%, marca † em `analise_vc.md`), deixam de ser
> significativos: comuns −27% e −24% (seção 1), o TVPI da 1x participativa, todo o `selic_smooth`
> (a "dose e resposta" da seção 2) e o TVPI/comuns do "playbook 2021" (seção 3). (B-011)
> (2) As linhas "2x participativa" e "1x participativa" usam antidiluição `none` contra a referência
> `wa`; com `wa`, os comuns da 2x participativa caem −17% (t = −1,6, n.s.). (B-009)
> (3) Os cenários de Selic mudam quantos meses a janela de IPO fica aberta (real 34, smooth 16,
> fixa 0, baixa 45), o que confunde volatilidade com o canal de saída. Teste com 8 sementes
> (`banca/teste_b001_janela_ipo.py`): com a janela sempre fechada, Selic fixa dá produção +3,9%
> (t = 0,8) em vez de +17,8% (t = 3,9), e Selic −4 p.p. dá −1,9% (t = −0,2) em vez de −13,4%.
> O efeito da seção 2 parece vir do canal de IPO, não da volatilidade. (B-001, REQUER RERODAR E2)
> (4) IPO: em E5b o DPI sobe só +0,03 (t = 1,0); em E5a os scale-ups caem −0,19 (t = −2,5). (B-010)
> (5) `resultados_vc.csv` foi gerado antes da correção B-019 (firma com caixa residual de ~1e-14
> recebia um mês extra de salários). O código atual não reproduz o CSV: REQUER RERODAR E1–E5.
> (6) "Recusas" conta firma-mês, não firmas: na semente 1, 102 recusas vêm de 5 firmas (uma
> recusa 49 meses seguidos). O "2,5 a 3 vezes mais recusas" da seção 1 mede duração, não frequência. (B-026)
> (7) Parâmetros trocados para os valores das fontes (`REFERENCIAS.md`): `q_ma` 0,01 → 0,0043 (Cochrane
> 2005), piso do fundador 0,15 → 0,11 (Broughman e Fried 2018) e `gamma` 1 → 3 (Puri e Zarutskie 2012).
> Os números abaixo são do código da tag `resultados-v1` e não valem para o código atual.
> REQUER RERODAR E1–E5. (B-036, B-037, B-038)

## Achado central

**No modelo, o boom de 2020–22 não fez estrago por causa de uma cláusula. Fez por causa do tamanho
do cheque.** Aportes grandes a preço inflado reduzem scale-ups, produção e bem-estar, e também pioram
o retorno do fundo. Disciplina de preço com cheques menores melhora **ao mesmo tempo** o fundo, o
fundador e a economia: nessa dimensão não há trade-off. As cláusulas duras fazem outra coisa:
**transferem** valor do fundador para o fundo sem mudar a economia real.

O mecanismo é o de Axtell somado a uma ideia antiga de finanças corporativas (o custo de agência do
fluxo de caixa livre, Jensen 1986). O caixa do aporte vira renda dos membros que não depende do
esforço de cada um. Isso reduz o esforço (efeito renda), atrai agentes que preferem lazer e acelera
o free-riding que, em Axtell, já é o que derruba as firmas grandes.

## 1. Qual cláusula mata o empreendedor?

Referência: preferência 1x não participativa com antidiluição weighted average (padrão de mercado).

| Configuração | Valor dos comuns (fundador e equipe) | TVPI do fundo | Firmas com comuns = 0 | Produção | Scale-ups |
|---|---|---|---|---|---|
| 2x participativa + full ratchet | **−27%** (−3,2) | **+0,47** (+4,4) | **+11 p.p.** (+10,7) | 0 (−0,1) | 0 (−0,3) |
| 2x participativa | −24% (−2,9) | +0,40 (+4,0) | +12 p.p. (+10,3) | 0 (−1,0) | 0 (−0,8) |
| 1x participativa | 0 (−1,1) | +0,29 (+2,7) | 0 (+1,7) | 0 | 0 |
| full ratchet (1x) | 0 (−1,0) | 0 (−0,5) | 0 | 0 | 0 |

* **A que mais tira do fundador é a preferência 2x participativa**, pior ainda com full ratchet: um
  quarto do valor dos comuns vai para o fundo. Mas, no modelo, isso é **transferência, não
  destruição**: produção, scale-ups e bem-estar não mudam.
* **A preferência 2x deixa 62% das investidas com ações comuns valendo zero** (contra 51%). Na vida
  real, opção de ação que vale zero não retém ninguém. O canal de incentivo do modelo (`rho`) é
  fraco, então esse efeito provavelmente está **subestimado** aqui.
* **A full ratchet faz o fundador fugir do down round**: as recusas de rodada sobem 2,5 a 3 vezes
  (+5 a +6) e os down rounds caem 26–35% (−4,6 a −9,0). É o que a imprensa registrou no Brasil em
  2022: nenhum down round público relevante, rodadas adiadas e demissões para esticar o caixa. O
  modelo **reproduz esse comportamento sem ter sido calibrado para ele**.
* **O que mata a firma não é cláusula, é cheque grande a preço inflado** (seção 3).

## 2. Qual indicador o governo deve controlar?

Todos os cenários partem da mesma economia em jan/2019. Só muda a trajetória dos juros dali em diante.

| Contrafactual (2019–2026) | Produção | Bem-estar | Scale-ups | TVPI | Valor dos comuns |
|---|---|---|---|---|---|
| Selic fixa na média (9,83%), sem oscilar | **+16%** (+4,8) | **+8,7%** (+4,9) | 0 | 0 | 0 |
| Selic com metade da oscilação, mesma média | +7% (+2,7) | +3,5% (+2,7) | +7% (+2,2) | 0 | 0 |
| Selic 4 p.p. mais baixa o tempo todo | −14% (−6,6) | −4,8% (−4,4) | −21% (−5,4) | 0 | 0 |
| Fed Funds fixo na média, sem o ciclo americano | 0 | 0 | 0 | **+0,32** (+2,8) | **+39%** (+3,7) |
| Janela de IPO sempre aberta | ~0 (robustez E5) | ~0 | ~0 | 0 | 0; DPI **+0,16 a +0,24** |

* **A volatilidade da Selic, não o nível.** Com a mesma Selic média, tirar metade da oscilação dá
  +7% de produção, e tirar toda dá +16%. Há dose e resposta. O que destrói valor é a
  imprevisibilidade: valuations sobem com o juro a 2% e desabam a 13,75%, e as firmas financiadas no
  pico ficam presas a preferências acima do que valem (pico de 62% em 2022, que não foi calibrado).
* **Juro baixo não ajuda por esse canal.** A Selic 4 p.p. menor *reduz* scale-ups em 21%, porque mais
  dinheiro barato vira cheques maiores (seção 3). **Cuidado**: o modelo só tem o canal do VC. Não tem
  crédito bancário, demanda nem câmbio. Isso **não** é recomendação de juro alto. A leitura correta é
  que liquidez abundante, sozinha, não cria empresas melhores e pode piorar a alocação.
* **O juro que mais pesa no VC brasileiro é o americano.** Nos dados, o Fed explica cerca de 4 vezes
  mais a queda de 2021 a 2023 do que a Selic (regressão abaixo). No modelo, o ciclo do Fed atinge o
  retorno dos fundos e o patrimônio dos fundadores, não a economia real. O governo não controla o
  Fed, mas pode reduzir a dependência de capital estrangeiro "turista" com capital doméstico de longo
  prazo. Isso é interpretação, não resultado do modelo.
* **Janela de IPO aberta** antecipa caixa aos investidores (DPI +0,16 a +0,24), mas quase não muda a
  economia real. O primeiro resultado (produção −7%) era artefato e foi descartado no teste E5.

## 3. O que é melhor para os fundos?

Referência: prêmio de valuation kappa = 1 (paga mais quando sobra dinheiro) e compra de 20% por rodada.

| Estratégia | TVPI | DPI | Valor dos comuns | Scale-ups | Produção | Bem-estar |
|---|---|---|---|---|---|---|
| **Sem prêmio + cheques pequenos (f = 10%)** | **+0,35** (+3,2) | **+0,43** (+8,4) | **+36%** (+3,4) | **+16%** (+3,7) | **+15%** (+4,5) | **+8%** (+5,0) |
| Sem prêmio, f = 20% | +0,22 (+2,2) | +0,23 (+2,9) | +16% (+2,0) | +8% (+3,1) | +3% (+1,6) | +2% (+1,8) |
| Cheques grandes (f = 35%) | 0 (−0,5) | 0 | 0 | **−34%** (−9,6) | **−11%** (−6,5) | **−7%** (−9,0) |
| **"Playbook 2021": prêmio alto + cheques grandes** | **−0,23** (−2,2) | −0,13 (−1,7) | **−24%** (−2,2) | **−36%** (−9,3) | **−18%** (−10,1) | **−11%** (−12,7) |

* **A melhor estratégia é não pagar prêmio quando sobra dinheiro e investir em cheques menores, em
  etapas.** TVPI de 1,63x contra 1,28x, e **DPI de 1,0x contra 0,58x**: o dinheiro volta de
  verdade, não fica só no papel. É a única dimensão em que fundo, fundador e economia ganham juntos.
* **O "playbook de 2021"** (cheques gigantes a valuations inflados para conseguir alocar o dinheiro)
  é o pior em todas as métricas, inclusive para o próprio fundo. É o fenômeno que motivou
  este trabalho, e o modelo o reproduz.
* **Preferência participativa e 2x aumentam o TVPI** (+0,29 a +0,47), mas à custa do fundador. O
  modelo não tem reputação: fundadores bons evitando fundos agressivos poderia anular esse ganho.

## Validação e o que é emergente

* **Replicação de Axtell**: o expoente da distribuição de tamanho fica em −2,38 ± 0,22, contra −2,28
  no artigo (ordem de atualização de Furtado et al.).
* **Ciclo de VC**: correlação de 0,86 (em log) entre o investido por ano no modelo e na Dealroom, com
  o pico em 2021 e o colapso em 2023. Isso é **parcialmente circular**: a oferta de capital foi
  estimada com esses dados. O modelo subestima o pico (2,4x contra 3,9x) e exagera o colapso.
* **Emergente, sem calibração**: (a) o pico de firmas com comuns zerados em **2022**, um ano depois do
  pico de aportes, que é a ressaca dos valuations de 2021; (b) a fuga do down round com full ratchet;
  (c) o cheque grande prejudicando o próprio fundo.
* **Oferta de capital estimada**: `log(VC) = 1,29 − 0,049·Selic − 0,334·FedFunds + 0,226·t`,
  2017–2025, n = 9, R² = 0,79. São nove pontos: indicação, não prova.

## Limites (o que dizer à banca)

1. **Modelo estilizado.** Os resultados são comparações entre cenários, não previsões. 1.000 agentes
   não geram firmas do tamanho das reais.
2. **O mecanismo central é uma hipótese.** O caixa do aporte entra como renda igual para todos,
   independente do esforço. Se na vida real o caixa fosse sempre atrelado a metas, o efeito do
   "dinheiro demais" seria menor.
3. **Smart money (γ = 1) foi calibrado** para dar TVPI ~1,8x com juros estáveis. Sem ele o VC só
   transfere caixa.
4. **Só o canal do VC.** Sem crédito, demanda, câmbio ou setor público. As conclusões sobre a Selic
   valem só para esse canal.
5. **As firmas ainda não são brasileiras.** Os agentes usam os parâmetros de Axtell. Calibrar com a
   RAIS é o próximo passo.
6. A mortalidade das investidas está **censurada** (muitas ainda vivas em nov/2026). Por isso as
   conclusões usam valor, scale-ups e produção, não a mortalidade.

## Como transformar isso em tese testável com dados brasileiros

O modelo gera previsões que dá para checar fora dele:

* **P1 (cheque):** startups cuja rodada é grande em relação ao seu tamanho (aporte por funcionário)
  devem ter **menor** crescimento posterior de emprego e produtividade. Dados: Distrito, Crunchbase
  ou Sling Hub, cruzados com a RAIS por CNPJ.
* **P2 (safra):** as safras de 2021 devem ter mais down rounds adiados, recusas e demissões, e
  menos saídas, do que as de 2018–2019, mesmo controlando o setor.
* **P3 (cláusulas):** com full ratchet, menos down rounds e mais rodadas-ponte ou notas conversíveis.
  Dados: term sheets ou documentos societários, que são difíceis de obter (pode começar com
  entrevistas com advogados de VC).
* **P4 (juros):** a sensibilidade dos valuations brasileiros ao Fed Funds deve ser maior que à
  Selic, em dados mensais de rodadas.

## Reproduzir

```powershell
python -m analise.experimentos_vc E1 E2 E3 E4 E5a E5b --seeds 12
```

```powershell
python -m analise.analise_vc --md resultados/analise_vc.md
```

```powershell
python -m analise.figuras_vc
```

```powershell
python -m analise.viz_experimentos
```

```powershell
python -m analise.viz3d --compare real selic_smooth
```
