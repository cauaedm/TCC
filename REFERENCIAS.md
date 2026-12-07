# Base na literatura de cada decisão do modelo

Regra do trabalho: **nenhuma decisão de modelagem sem artigo**. Cada mecanismo e cada valor de
parâmetro precisa de uma fonte (artigo, livro-texto ou estimação com dados citados). O que não tem
fonte está marcado e é pendência: achar a fonte, estimar com dados ou mostrar que o resultado não
depende do valor (sensibilidade).

Status: **base** = mecanismo e valor vêm da fonte; **mecanismo** = a fonte sustenta o mecanismo, mas
o valor foi escolhido por nós; **estimado** = estimado por nós com dados citados; **sem base** = falta
fonte. A coluna "conferido" diz se a referência já foi checada no texto original (página/tabela).
Referências marcadas "não" foram listadas de memória e precisam ser conferidas antes de ir para o texto.

## Replicação (axtell_firms.py)

| Decisão | Valor | Fonte | Status | Conferido |
|---|---|---|---|---|
| Agentes, utilidade Cobb-Douglas, O = aE + bE^β, divisão igual, 2 amigos, θ ~ U[0,1] | A = 1000, a = b = 1, β = 2 | Axtell (1999), Tabela 2 | base | sim |
| Números de teste (U sozinho 0,799; Nash e* = 0,4215) | | Axtell (1999), p. 12 e 23 | base | sim |
| Ordem de atualização "furtado" | | Furtado e Eberhardt (IPEA), código CoMSES 4948 (replicação de Axtell 2013) | base (o artigo de 1999 não especifica) | parcial: código lido, texto não |
| Ajuste da lei de potência por OLS em log p(s) | sem s = 1, freq. ≥ 1e-5 | Axtell (1999) | base, mas criticável: Clauset, Shalizi e Newman (2009) mostram viés do OLS e recomendam máxima verossimilhança | não |
| Benchmark empírico do expoente | | Axtell (2001) | base | não |

## Extensão com VC (axtell_vc.py)

| Decisão | Valor | Fonte | Status | Conferido |
|---|---|---|---|---|
| 1 período = 1 mês, 4% dos agentes ativados por mês | `act = 0.04` | Axtell (2013, 2018); Furtado e Eberhardt | base | não |
| Valor da firma por múltiplo de Gordon | m = 1/(r + spread) | Gordon (1959) | mecanismo | não |
| Spread do múltiplo | 4% | — | **sem base** (candidato: prêmio de risco de ações do Brasil menos crescimento, Damodaran) | — |
| Taxa nominal no múltiplo (B-021) | Selic nominal | contraria a regra de Fisher: fluxo real se desconta a taxa real | **sem base** | — |
| Parte do valor das ações percebida como renda | `rho = 0.01` | — | **sem base** (candidato: Hall e Woodward, 2010, valor certo-equivalente do patrimônio do empreendedor) | — |
| Oferta de capital responde aos juros | semi-elasticidades 4,9 (Selic) e 33,4 (Fed Funds) | estimado: Dealroom, BCB, FRED 2017–2025 (n = 9). Mecanismo: Gompers e Lerner (1998); Jeng e Wells (2000) | estimado (script ausente, B-004) | — |
| Orçamento de referência | `B0 = 30` | — | **sem base** (é escala do modelo; precisa de sensibilidade) | — |
| "Dinheiro demais infla o valuation" | π = κ·max(0, B/B0 − 1), κ = 1 | Gompers e Lerner (2000), *money chasing deals* | mecanismo (κ pode ser calibrado com a elasticidade estimada lá) | não |
| Fração comprada por rodada | `f = 0.20` | — | **sem base** (candidatos: Kaplan e Strömberg, 2003; dados de rodadas brasileiras) | — |
| Preferência de liquidação, participativa, antidiluição | 1x não participativa, weighted average | Kaplan e Strömberg (2003), frequências das cláusulas; Metrick e Yasuda (2010), cascata e fórmulas | base | não |
| Fórmula da antidiluição broad-based | (A + C)/(A + B) | Metrick e Yasuda (2010) | base | não |
| Valor com preferências ≠ pós-money | | Gornall e Strebulaev (2020) | base | não |
| Caixa queimado em T meses como salário | `T = 18` | — | **sem base** | — |
| Follow-on quando restam 3 meses de caixa | 3·burn | — | **sem base** | — |
| Fundo não acompanha se V_pre < 25% do pós-money anterior | `follow_min = 0.25` | — | **sem base** | — |
| Fundador recusa rodada abaixo de um piso | `founder_floor = 0.15` | — | **sem base** (só imprensa; testado em E4) | — |
| Tamanho mínimo para a primeira rodada | `s_min = 5` | — | **sem base** | — |
| Smart money: firma investida produz mais | `gamma = 1`, calibrado pelo TVPI | mecanismo: Hellmann e Puri (2002); Chemmanur, Krishnan e Nandy (2011) | mecanismo (valor calibrado no próprio resultado: circular; Chemmanur et al. dão uma magnitude de produtividade usável) | não |
| Janela de IPO depende dos juros | Selic ≤ 7% | mecanismo: Lerner (1994); Lowry (2003); Ritter e Welch (2002) | mecanismo (limiar sem base; pode ser estimado com IPOs da B3 x Selic) | não |
| Valor mínimo para IPO, probabilidade de M&A | `V_ipo = 800`, `q_ma = 0.01` | — | **sem base** | — |
| Liquidação: fundo recupera min(caixa, preferência) | | Metrick e Yasuda (2010), cascata | base | não |

## Método

| Decisão | Fonte | Status | Conferido |
|---|---|---|---|
| Diferenças pareadas por semente (números aleatórios comuns) | Law (2015), cap. de redução de variância | base, mas só vale no E2 (B-017, B-027) | não |
| Correção para múltiplas comparações | Benjamini e Hochberg (1995) | base | não |
| Descrição do modelo | Grimm et al. (2020), protocolo ODD | **falta**: a banca vai esperar o modelo descrito em ODD | — |

## Lista de referências (conferir antes de citar)

* Axtell, R. (1999). The emergence of firms in a population of agents. Santa Fe Institute WP 99-03-019.
* Axtell, R. (2001). Zipf distribution of U.S. firm sizes. *Science*, 293, 1818–1820.
* Axtell, R. (2018). Endogenous firm dynamics and labor flows via heterogeneous agents. In Hommes e
  LeBaron (orgs.), *Handbook of Computational Economics*, v. 4. (A versão de 2013 é o working paper.)
* Benjamini, Y.; Hochberg, Y. (1995). Controlling the false discovery rate. *JRSS B*, 57(1).
* Chemmanur, T.; Krishnan, K.; Nandy, D. (2011). How does venture capital financing improve
  efficiency in private firms? *Review of Financial Studies*, 24(12).
* Clauset, A.; Shalizi, C.; Newman, M. (2009). Power-law distributions in empirical data. *SIAM Review*, 51(4).
* Furtado, B.; Eberhardt, I. Replicação de Axtell (2013) para Belo Horizonte. IPEA; código no
  CoMSES Net, modelo 4948. (Título exato a conferir.)
* Gompers, P.; Lerner, J. (1998). What drives venture capital fundraising? *Brookings Papers on
  Economic Activity: Microeconomics*.
* Gompers, P.; Lerner, J. (2000). Money chasing deals? The impact of fund inflows on private equity
  valuations. *Journal of Financial Economics*, 55(2).
* Gordon, M. (1959). Dividends, earnings, and stock prices. *Review of Economics and Statistics*, 41(2).
* Gornall, W.; Strebulaev, I. (2020). Squaring venture capital valuations with reality. *Journal of
  Financial Economics*, 135(1).
* Grimm, V. et al. (2020). The ODD protocol for describing agent-based and other simulation models:
  a second update. *JASSS*, 23(2).
* Hall, R.; Woodward, S. (2010). The burden of the nondiversifiable risk of entrepreneurship.
  *American Economic Review*, 100(3).
* Hellmann, T.; Puri, M. (2002). Venture capital and the professionalization of start-up firms.
  *Journal of Finance*, 57(1).
* Jeng, L.; Wells, P. (2000). The determinants of venture capital funding: evidence across
  countries. *Journal of Corporate Finance*, 6(3).
* Kaplan, S.; Strömberg, P. (2003). Financial contracting theory meets the real world. *Review of
  Economic Studies*, 70(2).
* Law, A. (2015). *Simulation Modeling and Analysis*, 5ª ed. McGraw-Hill.
* Lerner, J. (1994). Venture capitalists and the decision to go public. *Journal of Financial
  Economics*, 35(3).
* Lowry, M. (2003). Why does IPO volume fluctuate so much? *Journal of Financial Economics*, 67(1).
* Metrick, A.; Yasuda, A. (2010). *Venture Capital and the Finance of Innovation*, 2ª ed. Wiley.
* Ritter, J.; Welch, I. (2002). A review of IPO activity, pricing, and allocations. *Journal of
  Finance*, 57(4).
