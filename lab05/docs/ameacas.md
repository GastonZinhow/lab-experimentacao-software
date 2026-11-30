# Ameaças à validade

> Issue #109. Para cada ameaça: o tipo (conclusão, interna, construto, externa), a evidência que temos nos nossos próprios dados e a mitigação usada. Números de `resultados/tabelas/validacao.md`, `triangulacao.csv` e `testes.csv`/`testes.md`, gerados pelo comando único com os dados coletados até 2026-11-25.

O estudo é **observacional e retrospectivo**: comparamos o que GitHub e GitLab **publicaram** nas páginas de status entre 2025-11-01 e 2026-10-31. Nenhuma das ameaças abaixo é eliminada por completo. O objetivo é deixar claro **quanto** cada uma pode mudar a conclusão e o que fizemos para reduzir isso.

## Resumo

| # | Ameaça | Tipo | Evidência nos nossos dados | Mitigação | Risco que sobra |
|---|---|---|---|---|---|
| C1 | A página de status não é a confiabilidade real: só aparece o que a empresa decide publicar | Construto | Os relatórios mensais do GitHub cobrem só 64 de 290 incidentes do status (22,1%); as duas fontes são da mesma empresa | Chamamos a métrica de **incidentes publicados**; triangulação; nenhuma afirmação sobre falhas não publicadas; [disponibilidade.md](disponibilidade.md) mostra o mesmo mês entre 81% e 100% conforme a definição | Alto |
| C2 | Cada empresa tem seu critério para abrir, classificar e fechar incidente | Construto | GitHub publica 290 incidentes no ano (191 `minor`); GitLab 133. Parte da diferença pode ser política de publicação, não falha | Mesmas regras de normalização nas duas; análise por componente; sensibilidade sem o maior incidente | Alto |
| C3 | "Duração" mede comunicação, não impacto | Construto | GitHub: 47 de 64 pares (73,4%) batem ±15 min com o relatório, mas o p90 da diferença de duração é 24 min. GitLab: na issue de produção #20878 o impacto durou 871 min, e o status registrou 379 min, começando 517 min depois | Mediana e testes de postos; triangulação usada para qualificar, não para reescrever durações | Médio |
| C4 | Incidentes deixados abertos em *monitoring* inflam a duração | Construto | 14 dos 133 incidentes do GitLab passam de 24 h (2 de 290 no GitHub) | Resumo principal = mediana/IQR; Mann-Whitney; sensibilidade **sem o maior incidente** de cada plataforma | Médio |
| C5 | Incidentes retroativos não têm duração estruturada | Construto | 17 no GitHub (0 no GitLab) | Entram na frequência e ficam fora da duração, sem imputação; sensibilidade **sem retroativos** | Baixo |
| C6 | O GitLab não publica impacto no iCal, e as escalas de impacto são diferentes | Construto | `impacto` vazio nos 133 incidentes do GitLab | Q3 (gravidade) só é descrita para o GitHub; a sensibilidade "só `major`/`critical`" **não pôde ser executada** e está registrada assim em `testes.csv` | Alto para Q3 |
| C7 | Componente do GitLab inferido pelo título | Construto / interna | 127 de 133 incidentes do GitLab (95%) e 54 do GitHub classificados por regra de título; 66 ficaram `sem_componente` (60 no GitHub, 33 deles "Disruption with some GitHub services") | Regras escritas em `dados/regras_titulo.csv`, aplicadas igualmente; `origem_componente` em cada linha; conferência por outra pessoa | Médio |
| C8 | Categoria vazia por limitação da regra de título | Construto | O GitLab ficou com **0 incidentes de Pages** e só 2 de API e 2 de pacotes no ano. Isso provavelmente reflete títulos que não citam o componente, não ausência de falhas. Por isso as diferenças "por componente" nessas categorias (razão de taxas 10,5 em API, 5 em pacotes) são frágeis | Resultados por categoria tratados como exploratórios; Pages, API e pacotes não entram na conclusão; conclusão principal no total comparável | Alto para essas 3 categorias |
| I1 | Mudança de política de comunicação durante a janela | Interna | Não verificamos mudança de política, mas ela não pode ser descartada: há incidentes retroativos do GitHub espalhados por toda a janela (o primeiro em 04/11/2025) e os relatórios mensais mudam de formato ao longo do ano | Série mensal mostrada no dashboard; teste pareado por mês; interpretação restrita à janela | Médio |
| I2 | Migração de infraestrutura do GitHub para o Azure em 2026 | Interna | Os relatórios de julho e outubro descrevem migração em andamento e incidentes ligados a ela | Documentada como evento só de uma plataforma; não atribuímos a diferença à "qualidade" da plataforma | Médio |
| I3 | Granularidade diferente dos componentes | Interna | GitHub publica 11 componentes; GitLab 23 (ex.: runners separados por sistema operacional) | Mapa de componentes equivalentes (#99); "web" unificada; teste por categoria com Holm | Médio |
| I4 | Instrumento diferente por plataforma (coletor automático × arquivo salvo à mão) | Interna | GitHub: 307 respostas de histórico e incidentes mais 56 páginas de uptime oficial, todas do githubstatus.com (fora de `/api/`); GitLab: 1 arquivo iCal | Dados brutos versionados com sha256 no manifesto; o processamento é o mesmo e não acessa a internet | Baixo |
| I5 | Variáveis não controladas (escala de uso, número de clientes, equipes) | Interna | GitHub declara 225 mi+ de desenvolvedores; GitLab 50 mi+ de usuários | Sem afirmação causal; resultado descrito como diferença observada | Alto para causa |
| K1 | Poucas unidades na frequência (n = 12 meses) | Conclusão | Poder limitado do Wilcoxon pareado | Razão de taxas com IC 95% por bootstrap; teste exato de Poisson como complementar | Médio |
| K2 | Muitas comparações | Conclusão | 2 hipóteses + 6 categorias × 2 + sensibilidades | Holm entre as duas hipóteses e dentro de cada família; só H-F e H-R são confirmatórias | Baixo |
| K3 | Incidentes não independentes (cascatas, mesma causa) | Conclusão | No GitHub, 184 dos 290 incidentes caem em dias com 2 ou mais incidentes (GitLab: 49 de 133); ex.: os dois incidentes de 07/10/2026 têm a mesma causa | Wilcoxon por mês (a unidade é o mês, não o incidente); efeitos com IC | Médio para H-R |
| K4 | Sobredispersão das contagens | Conclusão | Variância/média = 1,40 (GitHub) e 1,39 (GitLab) nas contagens comparáveis | Teste principal não supõe Poisson; o de Poisson aparece com a dispersão ao lado | Baixo |
| K5 | Caudas longas e valores extremos | Conclusão | Média da duração 2 a 3 vezes a mediana nas duas plataformas | Testes de postos; Welch no log como sensibilidade; sem o maior incidente | Baixo |
| K6 | Escolher o teste depois de ver o resultado | Conclusão | — | Plano de análise escrito em 2026-11-19, antes da coleta completa (só o piloto de outubro do GitHub tinha sido visto) | Baixo |
| E1 | GitHub.com e GitLab.com não representam GitHub Enterprise Server, GitLab self-managed nem GitLab Dedicated | Externa | As páginas de status cobrem só o SaaS | Conclusões restritas ao SaaS | — |
| E2 | Os 12 meses podem ser atípicos | Externa | 2026 foi turbulento para o GitHub (migração, cobertura da imprensa) | Janela fechada e declarada; nenhuma extrapolação para outros anos | Alto |
| E3 | Só os componentes comuns entram na comparação | Externa | 121 incidentes do GitHub e 42 do GitLab tocam `fora_do_escopo` (Copilot, Duo, Codespaces, ...) | Resultado vale para git, API, web, CI/CD, pacotes e Pages | — |
| E4 | Outros serviços (Bitbucket, Azure DevOps) | Externa | Não estudados | Sem generalização para "plataformas de código" em geral | — |

## Construto: a página de status mede a confiabilidade real?

Não por inteiro. A página mede **o que a empresa decidiu publicar**. O fornecedor decide quando um problema vira incidente, quais componentes e impacto marcar, quando agrupar eventos e quando declarar a resolução. Equipes diferentes usam critérios diferentes. É o cenário de **Goodhart e Campbell** do [GQM](gqm.md#as-métricas-podem-ser-jogadas): se publicar menos fosse a meta, a página mostraria menos.

O que os nossos dados mostram sobre isso:

- **Cobertura:** o próprio GitHub, nos relatórios mensais, só fala de 22,1% dos incidentes que publicou no status. Ou seja, duas fontes oficiais da mesma empresa já recortam a realidade de formas diferentes.
- **Concordância de horários:** quando as duas fontes falam do mesmo incidente, elas concordam (73,4% batem ±15 min; diferença absoluta mediana menor que 1 min). Isso aumenta a confiança nos horários do status do GitHub.
- **O caso do GitLab** (#20878) mostra o contrário: a página de status começou 8,6 h depois do início do impacto descrito na issue de produção. Se isso for comum, as durações do GitLab estão **subestimadas** em relação ao impacto real, e a diferença real de duração entre as plataformas seria ainda maior que a observada. Com n = 1, isso fica como hipótese, não como medida.

**Consequência para a interpretação:** os resultados de H-F e H-R são diferenças entre **incidentes publicados**. Não dizem qual plataforma "falha mais" no sentido absoluto.

## Interna: o que mais pode explicar a diferença?

- **Política de comunicação durante a janela:** se uma empresa passa a publicar mais (por exemplo, incidentes retroativos ou menores), a contagem sobe sem que a plataforma piore. Não temos como verificar mudanças internas de política; por isso o dashboard mostra a série mês a mês, e não só o total, e a conclusão vale só para esta janela.
- **Migração para o Azure:** é um evento grande que só aconteceu em uma das plataformas. Incidentes ligados a ela inflam a frequência do GitHub neste período específico.
- **Granularidade dos componentes:** o mapa de equivalência (#99) junta componentes diferentes em categorias comuns. No GitLab, quase toda categoria vem de **regra de título** (95%), porque o iCal não traz componente. Uma regra errada move incidentes entre categorias. Mitigamos com regras escritas e versionadas, aplicadas às duas plataformas, e com a coluna `origem_componente`. A sensibilidade "só componente publicado" **não pôde ser executada**, porque não sobra nenhum incidente do GitLab.
- **Sem controle experimental:** escala de usuários, arquitetura e tamanho das equipes não são controlados. Nenhuma diferença encontrada deve ser lida como causa.

## Conclusão: os testes são confiáveis?

- **n = 12 meses** para a frequência: o teste pareado tem pouco poder, então o tamanho do efeito (razão de taxas com IC) pesa mais que o p-valor.
- **Múltiplas comparações:** só H-F e H-R são confirmatórias, com Holm entre elas. Comparações por componente usam Holm dentro de cada hipótese e são lidas como exploratórias.
- **Dependência entre incidentes:** incidentes do mesmo dia costumam ter a mesma causa. Isso viola a independência que o Mann-Whitney supõe e pode deixar o p-valor de H-R otimista. A frequência é menos afetada porque a unidade é o mês. Melhoria possível: bootstrap por blocos (dia ou semana).
- **Pré-registro:** os testes foram escolhidos no [plano de análise](plano_analise.md) antes da coleta completa, o que evita escolher o teste pelo resultado.

## Externa: até onde dá para generalizar?

- Só para **GitHub.com e GitLab.com (SaaS)**, nos **componentes comuns**, entre **nov/2025 e out/2026**.
- Não vale para GitHub Enterprise Server, GitLab self-managed ou GitLab Dedicated, que rodam em outra infraestrutura e não aparecem nessas páginas.
- 2026 foi um ano atípico para o GitHub. Outro ano pode dar outro resultado.

## O que os testes de sensibilidade mostram

Resultado principal ([testes.md](../code/resultados/tabelas/testes.md)): **o GitHub publicou 1,56 vez mais incidentes** nos componentes equivalentes (IC 95% 1,24 a 2,05; Wilcoxon p = 0,006), e **os incidentes do GitLab duram mais** (mediana 190 × 79 min; Cliff's δ = −0,46, efeito médio, IC −0,59 a −0,32; Mann-Whitney p < 0,001). Para cada ameaça que dava para testar, refizemos os testes:

| Ameaça | Sensibilidade | Frequência (razão de taxas, IC 95%) | Duração (Cliff's δ, IC 95%) | A conclusão muda? |
|---|---|---|---|---|
| — | Principal | 1,56 (1,24 a 2,05) | −0,46 (−0,59 a −0,32) | — |
| C5 | Sem os 8 retroativos comparáveis do GitHub | 1,47 (1,17 a 1,93) | (retroativos já não têm duração) | Não |
| C4, K5 | Sem o maior incidente de cada plataforma | 1,57 (1,22 a 2,10) | −0,46 (−0,60 a −0,32) | Não |
| K5 | Welch t no log da duração | — | p < 0,001 | Não |
| C7, I3 | Por categoria (Holm) | CI/CD 2,14 (rejeita); web 1,50 e git 1,79 (não rejeitam após Holm) | CI/CD −0,38, web −0,41, git −0,71 (todas rejeitam) | Duração: não. Frequência: a diferença vem principalmente de CI/CD |
| C7 | Só componente publicado | **Não executável**: nenhum incidente do GitLab tem componente publicado | | — |
| C6 | Só `major`/`critical` | **Não executável**: o GitLab não publica impacto | | — |

**Leitura:**

- A conclusão de **duração** é robusta: aparece no total, em cada categoria testável e em todas as sensibilidades executadas, sempre com efeito médio ou grande. A ameaça que mais pesa contra ela é **C3** (o que a duração mede), e o caso do GitLab sugere que a duração real do GitLab poderia ser ainda maior.
- A conclusão de **frequência** é mais frágil. Ela se mantém nas sensibilidades, mas por categoria só CI/CD sobrevive ao Holm, e o teste tem poucos meses (K1). A ameaça mais séria é **C2**: o GitHub publica muitos incidentes `minor`, e não sabemos se o GitLab publicaria os mesmos eventos. "O GitHub publica mais" é uma conclusão segura; "o GitHub falha mais" não é.
- As duas sensibilidades não executáveis (C6, C7) são limitações da fonte do GitLab. Para executá-las, seria preciso salvar à mão as páginas do histórico do GitLab, que trazem componente e impacto (opção (a) da seção 6.2 do [plano de coleta](plano_coleta.md)).
