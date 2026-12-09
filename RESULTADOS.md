# O que mata o empreendedor, o que o governo deve olhar e o que é melhor para os fundos

Resultados do modelo de Axtell (1999) estendido com capital de risco, cláusulas de term sheet e
juros reais (Selic e Fed Funds, jan/2019 a nov/2026). **Versão v2** (código `de4915e`, tag
`resultados-v2`): 504 simulações, 12 sementes por configuração, diferenças pareadas por semente.
Entre parênteses, a estatística t. † = sobrevive à correção de Benjamini-Hochberg (FDR 5%) entre
todas as células do experimento; só os efeitos com † são tratados como resultado.
Tabelas completas: `resultados/analise_vc.md`. Dados brutos: `resultados/resultados_vc.csv`.
A versão anterior (v1, antes das correções da banca) está em `resultados/v1/`.

**O que mudou da v1 para a v2.** Correção do caixa residual (B-019) e três parâmetros trocados pelos
valores das fontes (`REFERENCIAS.md`): M&A de 1% para 0,43% ao mês (Cochrane 2005), piso do fundador
de 15% para 11% (Broughman e Fried 2018) e smart money γ de 1 para 3 (Puri e Zarutskie 2012).

> **Ressalvas abertas** (`banca/PENDENCIAS.md`):
> * **B-039.** Com γ = 3 o TVPI da referência é 3,7x, alto em relação aos retornos de VC da
>   literatura. Leia o TVPI só como comparação entre cenários. O DPI (dinheiro de volta) depende
>   menos da marcação a mercado.
> * **B-001/B-040.** Os cenários de Selic mudam por quantos meses a janela de IPO fica aberta, e o
>   ganho do VC some na saída (hipótese sem fonte, mas necessária: com ganho persistente o modelo vira
>   uma firma só). A seção 2 separa os dois canais com a janela fixa (E2c/E2o).
> * **B-027.** Em E1, E3 e E4 a configuração vale desde o burn-in: as linhas comparam regimes de
>   longo prazo, não o mesmo boom com outra regra.
> * **B-026.** "Recusas" conta firma-mês, não firmas.

## Achado central

**Cheques grandes reduzem a economia real; cláusulas duras só transferem valor.** Os dois resultados
se mantêm da v1 para a v2. O que **não** se manteve: na v1, o cheque grande também piorava o retorno
do fundo ("não há trade-off"). Na v2 o TVPI sobe com o cheque grande. **Há trade-off**: o que é
bom para o retorno no papel do fundo é ruim para scale-ups e produção.

O mecanismo é o de Axtell somado ao custo de agência do fluxo de caixa livre (Jensen 1986). O caixa
do aporte vira renda dos membros que não depende do esforço de cada um. Isso reduz o esforço (efeito
renda), atrai agentes que preferem lazer e acelera o free-riding que, em Axtell, já derruba as
firmas grandes.

## 1. Qual cláusula mata o empreendedor?

Referência: preferência 1x não participativa com antidiluição weighted average (padrão de mercado).
Todas as linhas abaixo mantêm `wa`, exceto onde diz ratchet (corrige B-009).

| Configuração | Valor dos comuns | TVPI | DPI | Firmas com comuns = 0 | Produção | Scale-ups |
|---|---|---|---|---|---|---|
| 2x participativa + full ratchet | **−15%** (−5,0)† | **+0,75** (+7,1)† | +0,42 (+3,1)* | **+9 p.p.** (+6,3)† | 0 (−1,0) | 0 (+0,1) |
| 2x participativa | **−14%** (−3,9)† | **+0,65** (+3,7)† | +0,38 (+2,8)* | **+10 p.p.** (+8,9)† | 0 (+0,3) | 0 (−0,6) |
| 1x participativa | −8% (−2,1) | +0,30 (+1,7) | +0,19 (+1,3) | 0 (−0,4) | 0 | 0 |
| full ratchet (1x) | −6% (−1,9) | −0,26 (−1,8) | −0,20 (−1,6) | 0 (+1,3) | 0 | 0 |

* **A que mais tira do fundador é a preferência 2x participativa**: cerca de 15% do valor dos comuns
  vai para o fundo (na v1, 24–27%, sem sobreviver ao BH; na v2 sobrevive). É **transferência, não
  destruição**: produção, scale-ups e bem-estar não mudam.
* **A preferência 2x deixa ~10 p.p. a mais de investidas com ações comuns valendo zero** (46%
  contra 36%). Opção de ação que vale zero não retém ninguém; o canal de incentivo do modelo (`rho`)
  é fraco, então esse efeito provavelmente está **subestimado**.
* **A full ratchet faz o fundador fugir do down round**: as recusas sobem +100 firma-mês (+3,8)† e
  os down rounds caem 25% (−2,8, sem †). Com 2x participativa + ratchet: recusas +93 (+4,8)†. É o
  "evitar down round" que a imprensa registrou no Brasil em 2022, e o modelo não foi calibrado para
  isso. Como recusas contam firma-mês (B-026), o resultado mede também quanto tempo as firmas ficam
  presas, não só quantas recusam.
  **Aviso (B-050, 2026-12-09):** até o commit `5c77d0a` a recusa era contada mesmo quando o fundo não
  tinha orçamento para a rodada. Corrigido; a trajetória não muda, mas a contagem sim: com 4
  sementes, o efeito da ratchet sobre recusas cai de +75 para +40 firma-mês. Os números de recusas
  desta seção (v2) **REQUEREM RERODAR** E1/E4.

## 2. Qual indicador o governo deve controlar?

Os cenários de E2 (e os de E2o) partem da mesma economia em jan/2019 (testado em
`testes/test_determinismo.py`); os de E2c partem de outra, comum a eles (B-049).

| Contrafactual (2019–2026) | Produção | Bem-estar | Scale-ups | TVPI | DPI | Valor dos comuns |
|---|---|---|---|---|---|---|
| Janela de IPO sempre aberta | **−30%** (−19,3)† | −18% (−18,9)† | +10% (+5,7)† | +0,41 (+4,7)† | **+1,67** (+16,3)† | +9% (+3,5)† |
| Selic fixa na média (9,83%) | **+50%** (+17,9)† | +31% (+19,0)† | 0 (−0,2) | 0 (+1,4) | −1,00 (−3,8)† | +58% (+3,9)† |
| Selic com metade da oscilação | +16% (+8,1)† | +10% (+8,2)† | +15% (+4,6)† | 0 (+1,9) | 0 | +14% (+2,6) |
| Selic 4 p.p. mais baixa | **−32%** (−18,0)† | −18% (−16,7)† | −26% (−9,4)† | 0 (+1,4) | +0,73 (+6,5)† | +9% (+2,0) |
| Fed Funds fixo na média | 0 (+1,7) | 0 (+1,3) | 0 (−0,9) | **+1,26** (+7,6)† | +0,44 (+3,0)† | **+53%** (+10,0)† |

* **A tabela acima mistura dois canais (B-001).** A Selic decide por quantos meses a janela de IPO
  fica aberta (Selic ≤ 7%), e a firma que sai perde o ganho de produtividade do VC (γ = 3, que some na
  saída). Por isso "janela sempre aberta" derruba a produção em 30%, e a Selic fixa na média (a janela
  nunca abre) a aumenta em 50%. Esses números medem o canal de saída, não os juros.
* **Separando os canais (E2c/E2o, `resultados/analise_e2_janela.md`):** os mesmos cenários de Selic
  com a janela fixa, em todos os cenários. Gerados no commit `d58006a`, não no `de4915e` da v2: entre
  os dois, `modelo/` só mudou imports, caminho dos dados e docstring (`git diff -M de4915e d58006a --
  '*.py'`), então a simulação é a mesma (B-046).

  | Contrafactual | Janela sempre fechada: produção | scale-ups | TVPI | Janela sempre aberta: produção | scale-ups | TVPI | DPI |
  |---|---|---|---|---|---|---|---|
  | Selic fixa na média | +4% (+2,0) | 0 (−0,7) | 0 (+1,2) | +4% (+2,1) | **+23%** (+9,8)† | **+1,01** (+6,6)† | +0,75 (+4,0)† |
  | Selic com metade da oscilação | 0 (+0,7) | 0 (−0,3) | 0 (+1,9) | +3% (+1,8) | **+15%** (+8,8)† | +0,48 (+2,9)† | +0,37 (+2,5) |
  | Selic 4 p.p. mais baixa | 0 (+0,6) | 0 (−1,7) | 0 (+0,7) | **−16%** (−8,6)† | **−33%** (−12,7)† | −0,45 (−3,2)† | −0,60 (−4,6)† |

  * **Sem IPO, a trajetória da Selic não importa**: nenhum efeito sobrevive ao BH. (Com a janela
    fechada o M&A continua, DPI de 0,26 na referência; e a janela fica fechada também no burn-in,
    então E2c parte de outra economia em jan/2019, com produção de ~3.060 contra ~1.490 em E2o.
    Compare E2c só por dentro, não com E2/E2o; B-049, testado em `testes/test_determinismo.py`.)
  * **Com saídas, a volatilidade da Selic importa para scale-ups e para o retorno dos fundos**, com
    dose e resposta (metade da oscilação: +15%; nenhuma oscilação: +23% de scale-ups), mas quase não
    muda a produção total. O nível baixo piora tudo: mais dinheiro barato vira cheques maiores (seção 3).
  * Leitura: o efeito da Selic passa pela reciclagem de capital (saída → retorno → nova rodada). Isso
    é resultado do modelo com a hipótese de que o ganho do VC some na saída, que é necessária para o
    modelo ser estável (com ganho persistente a economia vira uma firma só, B-040).
* **O juro que mais pesa no fundo é o americano, e esse resultado se mantém.** Sem o ciclo do Fed, o
  TVPI sobe +1,26 (+7,6)†, o DPI +0,44 (+3,0)† e o valor dos comuns +53% (+10,0)†, sem efeito na
  produção. O Fed Funds não mexe na janela de IPO (que depende só da Selic), então esse resultado não
  sofre do problema acima. O governo não controla o Fed, mas pode reduzir a dependência de capital
  estrangeiro "turista" com capital doméstico de longo prazo. Isso é interpretação, não resultado do
  modelo.

## 3. O que é melhor para os fundos?

Referência: prêmio de valuation κ = 1 (paga mais quando sobra dinheiro) e compra de 20% por rodada.

| Estratégia | TVPI | DPI | Valor dos comuns | Scale-ups | Produção | Bem-estar |
|---|---|---|---|---|---|---|
| **Sem prêmio, f = 20%** | **+0,69** (+4,2)† | **+0,83** (+6,0)† | **+21%** (+5,0)† | 0 (−1,8) | 0 (+1,9) | 0 (+1,7) |
| Sem prêmio + cheques pequenos (f = 10%) | −0,34 (−2,7)† | +0,48 (+4,3)† | 0 (+0,0) | −9% (−2,7)† | **+10%** (+5,6)† | +6% (+4,8)† |
| Cheques grandes (f = 35%) | +0,81 (+4,0)† | −0,34 (−2,2) | +26% (+4,6)† | **−24%** (−8,6)† | **−10%** (−4,5)† | −8% (−5,3)† |
| **"Playbook 2021": prêmio alto + cheques grandes** | +0,94 (+3,7)† | −0,29 (−1,5) | +32% (+3,6)† | **−29%** (−8,3)† | **−17%** (−7,1)† | **−12%** (−8,1)† |

* **Não pagar prêmio quando sobra dinheiro é a melhor estratégia para o fundo**: TVPI de 4,4x contra
  3,7x e DPI de 2,7x contra 1,9x, sem custo para a economia. É a única linha sem perdedor.
* **O "playbook de 2021"** (cheques gigantes a valuations inflados) é o pior para a economia: −29%
  de scale-ups e −17% de produção. Para o fundo, o TVPI no papel sobe, mas o DPI não (−0,29, sem †):
  o ganho é marcação, não dinheiro devolvido. Na v1 o playbook também piorava o TVPI; na v2 não, e
  essa parte do "achado central" da v1 foi retirada.
* **Cheques pequenos** melhoram produção (+10%) e bem-estar (+6%), mas reduzem scale-ups (−9%) e o
  TVPI (−0,34). O trade-off entre crescer poucas firmas e espalhar o capital aparece aqui.
* **Preferência participativa e 2x aumentam o TVPI** (+0,65 a +0,75), à custa do fundador (seção 1).
  O modelo não tem reputação: fundadores bons evitando fundos agressivos poderiam anular esse ganho.

## O que se manteve da v1 para a v2

| Resultado | v1 | v2 |
|---|---|---|
| Cláusulas duras transferem valor sem mudar a economia | sim (comuns −24% a −27%, sem †) | **sim, com †** (−14% a −15%) |
| Full ratchet aumenta recusas | sim | **sim** (†) |
| Cheque grande reduz scale-ups e produção | sim | **sim** (†) |
| Cheque grande também piora o fundo ("sem trade-off") | sim | **não**: TVPI sobe, DPI não muda |
| Sem prêmio + cheque pequeno melhora tudo | sim | **não**: produção sobe, TVPI e scale-ups caem |
| Ciclo do Fed atinge fundo e fundador, não a economia | sim | **sim** (†) |
| Volatilidade da Selic, não o nível | sim (produção) | **em parte**: só com saídas, e sobre scale-ups e retorno, não produção (E2o) |
| Selic baixa reduz scale-ups | sim (−21%) | **sim** com a janela aberta (−33%)†; sem saídas, não |

## Validação e o que é emergente

* **Replicação de Axtell**: o expoente da distribuição de tamanho fica em −2,38 ± 0,22, contra −2,28
  no artigo (ordem de atualização de Furtado et al.).
* **Ciclo de VC**: correlação de 0,84 (em log, v2; 0,86 na v1) entre o investido por ano no modelo e
  na Dealroom, com o pico em 2021. Isso é **parcialmente circular**: a oferta de capital foi estimada
  com esses dados, e o ponto de 2019 coincide por construção (B-031). O modelo subestima o pico
  (2,4x contra 3,9x) e exagera o colapso (0,15x contra 0,65x em 2023).
* **Smart money calibrado por fonte externa**: γ = 3 reproduz o crescimento relativo de firmas com VC
  de Puri e Zarutskie (2012) (`analise/calibracao_gamma.py`), em vez de ser ajustado pelo TVPI.
* **Emergente, sem calibração**: (a) a fuga do down round com full ratchet; (b) o cheque grande
  reduzindo scale-ups e produção.
* **Oferta de capital estimada**: `log(VC) = 1,29 − 0,049·Selic − 0,334·FedFunds + 0,226·t`,
  2017–2025, n = 9, R² = 0,79. São nove pontos: indicação, não prova (script ausente, B-004).

## Limites (o que dizer à banca)

1. **Modelo estilizado.** Os resultados são comparações entre cenários, não previsões. 1.000 agentes
   não geram firmas do tamanho das reais.
2. **O mecanismo central é uma hipótese.** O caixa do aporte entra como renda igual para todos,
   independente do esforço. Se na vida real o caixa fosse sempre atrelado a metas, o efeito do
   "dinheiro demais" seria menor.
3. **O ganho do VC some na saída.** A literatura indica o contrário (Chemmanur et al. 2011; Brav e
   Gompers 1997), mas no modelo um ganho permanente supera o free-riding e a economia vira uma firma
   só (B-040). Com γ = 3, essa hipótese é o que faz a janela de IPO derrubar a produção; a seção 2
   mostra os juros com a janela fixa. E5 (ganho decaindo) cria firmas de 250 a 900 agentes, então
   não é robustez limpa.
4. **Retorno alto demais.** O TVPI da referência (3,7x) está acima da literatura (B-039). Um só
   parâmetro (γ) não acerta crescimento e retorno ao mesmo tempo.
5. **Só o canal do VC.** Sem crédito, demanda, câmbio ou setor público.
6. **As firmas ainda não são brasileiras.** Os agentes usam os parâmetros de Axtell. Calibrar com a
   RAIS é o próximo passo.
7. A mortalidade das investidas está **censurada** (muitas ainda vivas em nov/2026). Por isso as
   conclusões usam valor, scale-ups e produção, não a mortalidade.

## Como transformar isso em tese testável com dados brasileiros

* **P1 (cheque):** startups cuja rodada é grande em relação ao seu tamanho (aporte por funcionário)
  devem ter **menor** crescimento posterior de emprego e produtividade. Dados: Distrito, Crunchbase
  ou Sling Hub, cruzados com a RAIS por CNPJ.
* **P2 (safra):** as safras de 2021 devem ter mais down rounds adiados, recusas e demissões, e
  menos saídas, do que as de 2018–2019, mesmo controlando o setor.
* **P3 (cláusulas):** com full ratchet, menos down rounds e mais rodadas-ponte ou notas conversíveis.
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
python -m analise.experimentos_vc E2c E2o --seeds 12 --out resultados/resultados_e2_janela.csv
```

```powershell
python -m analise.analise_vc resultados/resultados_e2_janela.csv --md resultados/analise_e2_janela.md
```

```powershell
python -m analise.figuras_vc
```

```powershell
python -m analise.figuras_deck
```

```powershell
python -m analise.calibracao_gamma --seeds 12
```
