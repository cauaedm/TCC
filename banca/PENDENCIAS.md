# Pendências da banca

Tabela única de críticas. Status: aberta / corrigida AAAA-MM-DD / decisão do autor / descartada.
Detalhes de cada crítica no relatório da rodada em que foi criada (`banca/AAAA-MM-DD.md`).

| ID | Severidade | Status | Arquivo | Resumo |
|---|---|---|---|---|
| B-001 | crítica | corrigida 2026-12-07 (E2c/E2o separam os canais; RESULTADOS §2 reescrita; resta B-040) | `axtell_vc.py:25,267`, `RESULTADOS.md` §2 | Cenários de Selic confundidos com a janela de IPO (Selic ≤ 7%): aberta 34 meses no real, 16 no `selic_smooth`, 0 no `selic_const`, 45 no `selic_low`. O "efeito da volatilidade" pode ser o mesmo artefato (ganho γ some na saída) descartado em E5 |
| B-002 | importante | decisão do autor | `axtell_vc.py:91-92` | `selic_low` gera Selic nominal de −2% em 2020–21 e múltiplo m = 50 |
| B-003 | importante | corrigida 2026-12-07 | `experimentos_vc.py:60`, `analise_vc.py`, `figuras_deck.py` | CSV é aberto em modo append; rodar de novo duplica linhas e quebra o pareamento por semente |
| B-004 | importante | aberta | `axtell_vc.py:12-15`, `README.md` | Regressão da oferta de capital (n = 9, R² = 0,79) e a frase "o Fed explica 4x mais" não têm script nem dados de 2017–2018 no repositório |
| B-005 | menor | corrigida 2026-12-07 | `axtell_vc.py:16`, `README.md` | A tendência (+0,226/ano) da regressão não entra em B(t), sem documentação |
| B-006 | importante | corrigida 2026-12-07 | `README.md` | Gap da replicação só citado pelo expoente; tamanho médio, produção média e nº de firmas também divergem; "±" era desvio-padrão, não erro padrão |
| B-007 | importante | corrigida 2026-12-07 | `axtell_firms.py`, `resultados_replicacao.csv` | Nenhum comando gerava `resultados_replicacao.csv` |
| B-008 | menor | corrigida 2026-12-07 | `RESULTADOS.md:4` | "540 simulações + 48": o CSV tem 456 + 48 = 504 |
| B-009 | importante | corrigida 2026-12-07 (RESULTADOS v2 usa as linhas `wa`) | `RESULTADOS.md` §1 | Linhas "2x participativa" e "1x participativa" usam antidiluição `none` contra referência `wa`: mudam duas cláusulas de uma vez |
| B-010 | importante | corrigida 2026-12-07 (RESULTADOS v2 cita E5a e E5b) | `RESULTADOS.md` §2 | IPO: "DPI +0,16 a +0,24" omite E5b (+0,03, t = 1,0); "~0" na economia real omite scale-ups −0,19 (t = −2,5) em E5a |
| B-011 | crítica | corrigida 2026-12-07 (RESULTADOS v2 só trata como resultado o que tem †) | `analise_vc.py`, `RESULTADOS.md` | ~300 testes sem correção para múltiplas comparações. Com Benjamini-Hochberg, 23 de 116 células com * caem, entre elas comuns −27% (2x part. + ratchet), `selic_smooth` e o TVPI do "playbook 2021" |
| B-012 | menor | corrigida 2026-12-07 | `axtell_vc.py:182` | Condição `f in members` sempre verdadeira |
| B-013 | importante | decisão do autor | `axtell_vc.py:246` | Firma que fez IPO/M&A continua na economia e pode receber nova rodada "seed" como negócio novo (conta duas vezes em `deals` e nas coortes) |
| B-014 | menor | corrigida 2026-12-07 | `figuras_deck.py:29-40` | Duplica `REFERENCE` e `paired()` de `analise_vc.py`; os dois podem divergir |
| B-015 | menor | corrigida 2026-12-07 | `RESULTADOS.md` §3 | Texto em segunda pessoa ("que você descreveu") |
| B-016 | menor | corrigida 2026-12-07 | `requirements.txt` | Faltavam `tabulate` (pandas `to_markdown`) e `scipy` |
| B-017 | importante | decisão do autor (REQUER RERODAR tudo) | `axtell_vc.py:173,268` | Um único gerador aleatório para ativação e M&A: depois de 2019 os cenários consomem números diferentes e o pareamento por semente só preserva o burn-in. Geradores separados reduziriam a variância das diferenças |
| B-018 | menor | corrigida 2026-12-07 | `axtell_vc.py:348-351` | O teste "sem VC volta ao Axtell furtado: tamanho médio ~3,5" dá 2,81 e passa só porque a faixa é 2,4–4,5; a extensão não reduz ao modelo replicado. Causa medida: ativação de 4% (com act=1.0 dá 3,53); comentário corrigido e faixa 2,6–3,0 |
| B-019 | importante | corrigida 2026-12-07 (v2 rerodada) | `axtell_vc.py:208-211` | `cash == 0.0` exato: o resíduo de ponto flutuante (~1e-14, em 46% dos casos) pagava um mês extra de salários sem dinheiro |
| B-020 | menor | corrigida 2026-12-07 | `axtell_vc.py:81` | Docstring de `rate_path` errada sobre quais cenários mantêm a média |
| B-021 | importante | decisão do autor (muda E1–E5) | `axtell_vc.py:9,171`, `README.md` | Múltiplo de Gordon com Selic nominal sobre produção real: em 2022, m = 5,6 (nominal) contra 9,1 (real) |
| B-022 | menor | corrigida 2026-12-07 | `analise_vc.py:120` | Asterisco com t crítico fixo 2,2 (só vale com 12 sementes sem NaN); agora p < 5% com os g.l. da célula |
| B-023 | importante | decisão do autor | `axtell_vc.py:221,248,266,315` | Rodadas com prêmio (1+π), mas saída e NAV sem: o prêmio nunca é recuperado, e "pagar caro piora o TVPI" fica em parte mecânico |
| B-024 | menor | aberta | `axtell_vc.py:173` | Ativação com reposição: na segunda ativação no mês, "ficar" compara com `U_last` da firma anterior |
| B-025 | menor | corrigida 2026-12-07 | `experimentos_vc.py:10` | Uso documentado sem E5a/E5b |
| B-026 | importante | aberta (nota adicionada; muda métrica) | `axtell_vc.py:218-233`, `RESULTADOS.md` §1 | "Recusas" conta firma-mês: semente 1, 102 recusas de 5 firmas (uma com 49 meses). "2,5 a 3x mais recusas" mede duração |
| B-027 | importante | aberta (README corrigido; decisão do autor) | `axtell_vc.py:139`, `README.md`, `analise_vc.py` | Cláusulas (E1), `f` (E3), piso e `rho` (E4) valem desde o burn-in: cada configuração chega a 2019 com outra economia. "Mesma economia inicial" e o pareamento só valem para E2 e `kappa` |
| B-028 | menor | corrigida 2026-12-07 | `test_determinismo.py` | Não havia teste de que os cenários compartilham o burn-in (base do pareamento do E2) |
| B-029 | menor | corrigida 2026-12-07 | `analise_vc.py:81`, `RESULTADOS.md:5` | Texto ainda dizia "t acima de 2,2 ~ 5%" depois da B-022 |
| B-030 | menor | aberta (decisão do autor) | `axtell_vc.py:138,269` | Burn-in de 2.000 meses com Selic de 6,5%, abaixo do limiar de IPO de 7%: a economia de partida é a de janela de IPO sempre aberta |
| B-031 | menor | aberta | `figuras_vc.py:37,45` | Correlação de 0,86 com n = 7 e as duas séries normalizadas por 2019: o ponto (0, 0) é forçado, sem IC nem p |
| B-032 | menor | aberta | `axtell_vc.py:322-346` | Na mesma tabela, TVPI/DPI/comuns usam só coortes de 2019+, mas recusas, down rounds e overhang incluem firmas investidas no burn-in |
| B-033 | importante | aberta | `axtell_vc.py:43-62`, `REFERENCIAS.md` | 12 decisões sem fonte (spread 4%, `rho`, `B0`, `f`, `T`, gatilho de 3 meses, `follow_min`, `founder_floor`, `s_min`, limiar de IPO 7%, `V_ipo`, `q_ma`). Regra do autor: tudo baseado em artigo. Para cada uma: fonte, estimação com dados ou sensibilidade |
| B-034 | importante | aberta | `axtell_firms.py:104-110` | Expoente por OLS em log p(s), como Axtell (1999); Clauset, Shalizi e Newman (2009) mostram que é enviesado. Reportar também a estimativa de máxima verossimilhança |
| B-035 | importante | aberta | `README.md` | Modelo não descrito no protocolo ODD (Grimm et al., 2020), padrão para ABM |
| B-036 | importante | corrigida 2026-12-07 (REQUER RERODAR E1–E5) | `axtell_vc.py:61,270` | `q_ma = 1%`/mês (11,4%/ano) só de M&A. Cochrane (2005, §7.1 e Tabela 1): ~10%/ano de IPO **mais** aquisição, metade aquisição, ou seja, ~0,4%/mês. O canal de M&A está ~2x acima da fonte |
| B-037 | importante | corrigida 2026-12-07 (γ = 3; REQUER RERODAR E1–E5) | `axtell_vc.py:58-59` | `gamma` é calibrado pelo TVPI, que é o resultado estudado (circular). Alvo independente: Puri e Zarutskie (2012, Tabela IV), emprego de 21,1 → 75,9 em 5 anos com VC contra 22,2 → 27,8 no pareado sem VC |
| B-038 | menor | corrigida 2026-12-07 (0,11; recusa segue sem fonte; REQUER RERODAR E4) | `axtell_vc.py:54` | Piso do fundador de 15% sem fonte. Broughman e Fried (2018): fundadores têm em média 11,1% dos votos no IPO, então aceitar ficar abaixo de 15% é comum. Ressalva: no modelo o piso vale para os comuns da equipe inteira |
| B-039 | importante | aberta (decisão do autor) | `axtell_vc.py:59`, `calibracao_gamma.py` | Com γ = 3 (crescimento de Puri e Zarutskie) o TVPI do cenário real vai para ~3,8x e a produção quase dobra (4 sementes: 1,20 → 3,84; 1.199 → 2.216). Um só parâmetro não acerta crescimento e retorno ao mesmo tempo. Conferir o TVPI contra uma fonte de retornos (ex.: Harris, Jenkinson e Kaplan, 2014) e decidir que canal falta (custo do fundo, taxa de administração, preço de saída) |
| B-040 | importante | aberta (limitação declarada; decisão do autor) | `modelo/axtell_vc.py:161-165` | A literatura (Chemmanur et al. 2011; Brav e Gompers 1997) indica que o ganho do VC persiste depois da saída, mas no modelo qualquer ganho permanente vira monopólio: com meia-vida infinita, 1 firma com 1.000 agentes e nenhum VC (γ = 1, 2 ou 3). Com meia-vida de 36–120 meses (E5a/E5b) surgem firmas de 250–900 agentes, então E5 não é robustez limpa. A hipótese "ganho some na saída" é necessária para o modelo ser estacionário, não vem da fonte |
