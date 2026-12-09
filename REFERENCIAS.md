# Base na literatura de cada decisão do modelo

Regra do trabalho: **nenhuma decisão de modelagem sem artigo**. Cada mecanismo e cada valor de
parâmetro precisa de uma fonte (artigo, livro-texto ou estimação com dados citados). O que não tem
fonte está marcado e é pendência: achar a fonte, estimar com dados ou mostrar que o resultado não
depende do valor (sensibilidade).

Status: **base** = mecanismo e valor vêm da fonte; **mecanismo** = a fonte sustenta o mecanismo, mas
o valor foi escolhido por nós; **estimado** = estimado por nós com dados citados; **sem base** = falta
fonte. A coluna "conferido" diz se a referência já foi checada no texto original (página/tabela).
Referências marcadas "não" foram listadas de memória e precisam ser conferidas antes de ir para o texto.

## Replicação (modelo/axtell_firms.py)

| Decisão | Valor | Fonte | Status | Conferido |
|---|---|---|---|---|
| Agentes, utilidade Cobb-Douglas, O = aE + bE^β, divisão igual, 2 amigos, θ ~ U[0,1] | A = 1000, a = b = 1, β = 2 | Axtell (1999), Tabela 2 | base | sim |
| Números de teste (U sozinho 0,799; Nash e* = 0,4215) | | Axtell (1999), p. 12 e 23 | base | sim |
| Ordem de atualização "furtado" | | Furtado e Eberhardt (IPEA), código CoMSES 4948 (replicação de Axtell 2013) | base (o artigo de 1999 não especifica) | parcial: código lido, texto não |
| Ajuste da lei de potência por OLS em log p(s) | sem s = 1, freq. ≥ 1e-5 | Axtell (1999) | base, mas criticável: Clauset, Shalizi e Newman (2009) mostram viés do OLS e recomendam máxima verossimilhança | não |
| Benchmark empírico do expoente | | Axtell (2001) | base | não |

## Extensão com VC (modelo/axtell_vc.py)

| Decisão | Valor | Fonte | Status | Conferido |
|---|---|---|---|---|
| 1 período = 1 mês, 4% dos agentes ativados por mês | `act = 0.04` | Axtell (2013, 2018); Furtado e Eberhardt | base | não |
| Valor da firma por múltiplo de Gordon | m = 1/(r + spread) | Gordon (1959) | mecanismo; **unidade inconsistente** (B-048): r é anual e O é produção mensal, então V = m·O vale m meses de produção, não m anos. Gordon com fluxo mensal daria 12·m | não |
| Spread do múltiplo | 4% | candidato: Damodaran (base `ctryprem`), prêmio maduro ~4,2% + risco-país do Brasil ~3,2% (jan/2026, via fonte secundária), menos o crescimento | **sem base** (com a fonte, spread = prêmio − crescimento; 4% implica ~3,4% de crescimento) | não (conferir na planilha do Damodaran) |
| Taxa nominal no múltiplo (B-021) | Selic nominal | contraria a regra de Fisher: fluxo real se desconta a taxa real | **sem base** | — |
| Parte do valor das ações percebida como renda | `rho = 0.01` | — | **sem base** (candidato: Hall e Woodward, 2010, valor certo-equivalente do patrimônio do empreendedor) | — |
| Oferta de capital responde aos juros | semi-elasticidades 4,9 (Selic) e 33,4 (Fed Funds) | estimado: Dealroom, BCB, FRED 2017–2025 (n = 9). Mecanismo: Gompers e Lerner (1998); Jeng e Wells (2000) | estimado (script ausente, B-004) | — |
| Orçamento de referência | `B0 = 30` | — | **sem base** (é escala do modelo; precisa de sensibilidade) | — |
| "Dinheiro demais infla o valuation" | π = κ·max(0, B/B0 − 1), κ = 1 | Gompers e Lerner (2000), *money chasing deals* | mecanismo (κ pode ser calibrado com a elasticidade estimada lá) | não |
| Fração comprada por rodada | `f = 0.20` | Carta (dados de plataforma, EUA, 2021–2025): mediana de ~20% vendidos no seed e na Série A, caindo para ~14% na B e ~10% na C. Não é artigo; falta fonte acadêmica (Kaplan e Strömberg, 2003, não foi lido) | dado de mercado (o valor bate para seed/A; o modelo usa 20% em todas as rodadas) | sim (posts da Carta) |
| Preferência de liquidação, participativa, antidiluição | 1x não participativa, weighted average | Kaplan e Strömberg (2003), frequências das cláusulas; Metrick e Yasuda (2010), cascata e fórmulas | base | não |
| Fórmula da antidiluição broad-based | (A + C)/(A + B) | Metrick e Yasuda (2010) | base | não |
| Valor com preferências ≠ pós-money | | Gornall e Strebulaev (2020) | base | não |
| Caixa queimado em T meses como salário | `T = 18` | candidato: Gompers (1995) estuda a duração entre rodadas (amostra de 794 firmas); o valor ainda não foi lido no texto | **sem base** até ler a tabela de Gompers. Sensibilidade (2026-12-08, `banca/sens_T.py`, 6 sementes): T = 12 ou 24 não muda produção nem scale-ups (\|t\| ≤ 1,3), mas baixa o TVPI (−0,55, t = −3,0; −0,26, t = −2,1) e mexe em down rounds e recusas. O valor importa para os resultados do fundo (B-047) | parcial: citação conferida (JF 50(5), 1461–89), número não |
| Follow-on quando restam 3 meses de caixa | 3·burn | — | **sem base** | — |
| Fundo não acompanha se V_pre < 25% do pós-money anterior | `follow_min = 0.25` | — | **sem base**. Sensibilidade (2026-12-09, `python -m banca.sens follow_min 0.25 0.10 0.50`, 6 sementes): produção e scale-ups não mudam (\|t\| ≤ 1,4), mas o TVPI cai nos dois lados (0,10: −0,45, t = −5,3; 0,50: −0,40, t = −2,8) e o DPI também (−0,24; −0,32). Como em T, a referência é o máximo do TVPI (B-052) | — |
| Fundador recusa rodada abaixo de um piso | `founder_floor = 0.11` (antes 0,15) | Broughman e Fried (2018): em 652 IPOs com VC, o poder de voto médio dos fundadores no IPO é 11,1% (6,3% três anos depois). Fundadores aceitam ficar abaixo de 15% com frequência. Ressalva: no modelo o piso vale para todos os comuns (equipe), não só o fundador | âncora da fonte para o nível; o mecanismo de recusa segue sem fonte (B-038) | sim (Tabela 5, Painel A) |
| Tamanho mínimo para a primeira rodada | `s_min = 5` | Puri e Zarutskie (2012): firmas recebem o primeiro VC com 21,1 empregados em média (ano 0), contra 22,2 no grupo pareado sem VC. Precisa de uma regra que converta agentes do modelo em empregados | escala de referência; valor sem base | sim (Tabela IV da versão NBER) |
| Smart money: firma investida produz mais | `gamma = 3`, calibrado em `analise/calibracao_gamma.py` | mecanismo: Hellmann e Puri (2002); Chemmanur, Krishnan e Nandy (2011), em que a produtividade sobe nas duas primeiras rodadas e depois fica constante. Alvo empírico não circular: Puri e Zarutskie (2012), Tabela IV, com o emprego indo de 21,1 para 75,9 em 5 anos com VC e de 22,2 para 27,8 sem VC (B-037) | estimado com alvo da fonte (alvo 2,87; γ = 3 dá 3,17 ± 0,67 com 12 sementes; γ = 1 é rejeitado) | parcial: Puri e Zarutskie sim; Chemmanur et al. só pelo resumo |
| Ganho do VC depois da saída (IPO/M&A) | `gamma_half_life`: 0 (some na saída) nos resultados v1 e v2 | Chemmanur, Krishnan e Nandy (2011): a vantagem de produtividade das investidas cresce por 4 anos após o aporte "e continua até a saída" (p. 3), e a produtividade média dobra após o aporte (Tabela 3, Painel A); Brav e Gompers (1997): IPOs com VC não têm desempenho anormal negativo no longo prazo, ao contrário dos IPOs pequenos sem VC. Nenhuma das fontes mostra perda do ganho na saída | o valor 0 **não tem base** na fonte, mas é necessário: com ganho persistente o modelo vira uma firma só (B-040). Limitação declarada | sim (Chemmanur et al., versão de trabalho); Brav e Gompers só pelo resumo |
| Janela de IPO depende dos juros | Selic ≤ 7% | mecanismo: Lerner (1994); Lowry (2003); Ritter e Welch (2002). Para o Brasil, só imprensa (último IPO na B3 em 2021; analistas falam em juros de um dígito, ~9%), sem artigo | mecanismo; limiar **sem base** (estimar com os IPOs da B3 x Selic, 2004–2025) | não |
| Probabilidade de M&A | `q_ma = 0.0043`/mês (antes 0,01) | Cochrane (2005): ~10% das rodadas vão a IPO **ou** aquisição por ano nos primeiros anos (§7.1); no destino final, 21,4% IPO e 20,4% aquisição (Tabela 1). Só aquisição: ~5%/ano, ou ~0,4%/mês. Aplicado em 2026-12-07 (B-036) | base | sim |
| Valor mínimo para IPO | `V_ipo = 800` | — | **sem base** | — |
| Scale-up = firma com 20 agentes ou mais (`summarize`, `axtell_vc.py:319`) | 20 | candidato: Eurostat-OECD, *Manual on Business Demography Statistics* (2007), "high-growth enterprise": ≥ 10 empregados e crescimento médio > 20%/ano por 3 anos. A definição é de **crescimento**, não de tamanho | **sem base** (B-051) | não (conferir a definição no manual) |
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
  efficiency in private firms? *Review of Financial Studies*, 24(12), 4037–4090. Conferido na versão de trabalho.
* Clauset, A.; Shalizi, C.; Newman, M. (2009). Power-law distributions in empirical data. *SIAM Review*, 51(4).
* Furtado, B.; Eberhardt, I. Replicação de Axtell (2013) para Belo Horizonte. IPEA; código no
  CoMSES Net, modelo 4948. (Título exato a conferir.)
* Broughman, B.; Fried, J. (2018). Do founders control start-up firms that go public? ECGI Law
  Working Paper 405/2018. Conferido.
* Cochrane, J. (2005). The risk and return of venture capital. *Journal of Financial Economics*,
  75(1), 3–52. Conferido.
* Gompers, P. (1995). Optimal investment, monitoring, and the staging of venture capital. *Journal of
  Finance*, 50(5), 1461–1489. Citação conferida; texto não lido.
* Gompers, P.; Lerner, J. (1998). What drives venture capital fundraising? *Brookings Papers on
  Economic Activity: Microeconomics*.
* Gompers, P.; Lerner, J. (2000). Money chasing deals? The impact of fund inflows on private equity
  valuations. *Journal of Financial Economics*, 55(2), 281–325. Citação conferida; magnitude não lida.
* Gordon, M. (1959). Dividends, earnings, and stock prices. *Review of Economics and Statistics*, 41(2).
* Gornall, W.; Strebulaev, I. (2020). Squaring venture capital valuations with reality. *Journal of
  Financial Economics*, 135(1).
* Grimm, V. et al. (2020). The ODD protocol for describing agent-based and other simulation models:
  a second update. *JASSS*, 23(2).
* Hall, R.; Woodward, S. (2010). The burden of the nondiversifiable risk of entrepreneurship.
  *American Economic Review*, 100(3).
* Puri, M.; Zarutskie, R. (2012). On the life cycle dynamics of venture-capital- and
  non-venture-capital-financed firms. *Journal of Finance*, 67(6), 2247–2293 (NBER WP 14250). Conferido na versão NBER.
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
* Brav, A.; Gompers, P. (1997). Myth or reality? The long-run underperformance of initial public
  offerings: evidence from venture and nonventure capital-backed companies. *Journal of Finance*,
  52(5), 1791–1821. Citação conferida; só o resumo.
* Carta. Dilution by round (posts de dados, carta.com/data, 2023–2025). Dado de plataforma, não é artigo.
* Damodaran, A. Country risk premiums (ctryprem), pages.stern.nyu.edu/~adamodar. Planilha atualizada duas vezes por ano.
