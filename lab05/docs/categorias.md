# Categorias de pesquisa — versão final (S03)

> Issue #113 (revisão da primeira versão da issue #98). Esta versão fecha a classificação com base no que foi **de fato executado**: coleta completa (#104), normalização (#105), descritiva (#107), triangulação (#106), testes (#108), ameaças (#109), disponibilidade (#111) e impacto (#112). A tabela final também está no dashboard, seção 2 (`lab05/code/secoes/secao_2_metodo.py`).

**Pergunta:** o GitHub e o GitLab diferem na frequência de incidentes e no tempo de recuperação, considerando apenas componentes equivalentes, nos 12 meses de 2025-11-01 a 2026-10-31?

**O que o grupo fez de fato:**

1. **Coletou** os incidentes publicados nas páginas de status: GitHub pelo histórico em JSON do githubstatus.com (coletor automático, 1 req/s, 307 respostas); GitLab pelo feed iCalendar do status.gitlab.com, **salvo à mão** porque o robots.txt bloqueia robôs em `/pages/*` (797 eventos desde 2018, 133 incidentes na janela).
2. **Normalizou** tudo no mesmo formato e classificou cada incidente nas categorias equivalentes; como o iCal do GitLab não traz componente nem impacto, 95% dos incidentes do GitLab foram classificados por **regras escritas sobre o título**.
3. **Descreveu e testou**: 134 incidentes comparáveis do GitHub e 86 do GitLab; Wilcoxon pareado por mês (H-F), Mann-Whitney (H-R), tamanho do efeito com IC por bootstrap, Holm e sensibilidades.
4. **Triangulou** com os 12 relatórios mensais de disponibilidade do GitHub, 1 issue de produção do GitLab e a medição independente citada pelo The Register.
5. **Traduziu** o resultado em impacto, com números públicos e três cenários.

Em nenhum momento o grupo interferiu no serviço: os incidentes já tinham acontecido e foram registrados pelas próprias empresas.

## Tabela final

| # | Categoria | Classificação final | Mudou desde a S01? | Justificativa curta |
|---|---|---|---|---|
| 1 | Natureza | **Aplicada** | Não | Responde a uma pergunta prática de quem escolhe ou opera uma plataforma; o resultado virou horas por mês para uma organização (#112) |
| 2 | Objetivos | **Descritiva**, com parte **exploratória** | Confirmada | Descreve e compara frequência e duração; a parte exploratória achou limites da fonte (iCal sem componente e impacto) e mostrou que "disponibilidade" vai de 81% a 100% conforme a definição |
| 3 | Abordagem | **Quantitativa**, com apoio **qualitativo** | Confirmada | Contagens e durações com testes e efeito; a leitura de títulos e relatórios só classificou e conferiu os dados |
| 4 | Procedimentos | **Pesquisa documental** com análise de dados de operação (*ex post facto*) e **triangulação de fontes** | Detalhada | Os dados são registros públicos das empresas; a triangulação foi executada com 3 tipos de fonte |
| 5 | Tempo | **Longitudinal retrospectivo** (com comparação transversal das durações) | Decidida | A frequência foi analisada como série de 12 meses pareados; as durações, como uma amostra única do período |
| 6 | Controle | **Observacional** (sem controle), com controle só de **comparabilidade** | Não | Nada foi manipulado; o grupo só controlou a régua: mesmos componentes, mesma janela, mesmas regras |
| 7 | Nível de evidência | **Baixo a moderado**: associação, não causa. **Moderado para H-R**, **baixo a moderado para H-F** | Refinada | Observacional, de fonte do próprio fornecedor; a triangulação confirmou os horários do GitHub (73,4% batem ±15 min), mas mostrou cobertura parcial (22,1%) e um caso de 8,6 h de atraso no GitLab |

## Justificativas

Cada categoria tem: **a classificação**, **o porquê com evidência do que foi executado**, **o que ela não é** e **como explicar em 30 segundos** (para a apresentação oral).

### 1. Natureza — aplicada

- **Por quê:** o objetivo é um resultado útil para quem depende do GitHub.com ou do GitLab.com, não uma teoria nova de confiabilidade. A pergunta nasceu de um problema real (a instabilidade do GitHub em 2026) e o resultado foi traduzido em impacto: no cenário central, uma organização passou **14,7 h/mês** com incidente aberto no GitHub e **22,7 h/mês** no GitLab ([impacto.md](impacto.md)).
- **Não é básica (pura):** não testamos nem propusemos um modelo geral de falhas; o resultado só vale para estes dois serviços e esta janela.
- **Em 30 segundos:** "É aplicada porque a pergunta vem de um problema prático — qual plataforma deixa a equipe mais tempo com incidente — e a resposta foi convertida em horas por mês para quem usa."

### 2. Objetivos — descritiva, com parte exploratória

- **Descritiva (núcleo):** descrevemos e comparamos as duas populações de incidentes — 11,2 × 7,2 incidentes/mês, mediana de 78,8 × 190,0 min — com estatística descritiva, testes de hipótese e tamanho do efeito.
- **Exploratória (o que não sabíamos antes e descobrimos):**
  - o iCal do GitLab **não publica componente nem impacto**, o que obrigou a classificar por título e impediu duas sensibilidades;
  - "duração" tem marcos diferentes (impacto × comunicação), visto na triangulação;
  - a "disponibilidade" do GitHub em abril/2026 vai de **81% a 100%** conforme a definição ([disponibilidade.md](disponibilidade.md)).
- **Não é explicativa:** não dizemos *por que* o GitHub publica mais incidentes ou por que os do GitLab duram mais (arquitetura, tráfego, migração para o Azure, política de comunicação). Causas aparecem só como contexto.
- **Em 30 segundos:** "Descritiva porque o centro é medir e comparar quantos incidentes e quanto duram. Teve parte exploratória porque, ao coletar, descobrimos que cada empresa registra incidentes de um jeito, e isso mudou a análise. Não é explicativa: não sabemos a causa."

### 3. Abordagem — quantitativa, com apoio qualitativo

- **Quantitativa:** as métricas são contagem por mês (razão), duração em minutos (razão), tempo entre incidentes (razão) e impacto (ordinal). As conclusões vêm de Wilcoxon, Mann-Whitney, Cliff's δ e razão de taxas com IC 95%.
- **Apoio qualitativo, usado em dois pontos e transformado em regra:**
  - **classificação por título:** ler títulos para decidir a categoria; para não depender de opinião, as decisões viraram regras escritas em `dados/regras_titulo.csv`, aplicadas igualmente às duas plataformas;
  - **leitura dos relatórios** do GitHub e da issue #20878 do GitLab, para conferir horários e interpretar casos extremos.
- **Não é mista "plena":** nenhuma conclusão principal vem da parte qualitativa; ela não gera achado próprio, só prepara e confere os dados.
- **Em 30 segundos:** "Quantitativa porque respondemos com números e testes. O qualitativo entrou só para classificar incidentes pelo título e conferir com os relatórios, e mesmo isso virou regra escrita."

### 4. Procedimentos — pesquisa documental / análise de dados de operação (*ex post facto*), com triangulação

- **Documental:** a fonte são documentos públicos produzidos pelas empresas — histórico do status, iCal, relatórios mensais, issue de produção, página de uptime.
- **Ex post facto:** os incidentes já tinham acontecido; a "variável independente" (ser GitHub ou GitLab) não foi atribuída pelo grupo.
- **Triangulação executada** (antes era só planejada), com três tipos de fonte:

  | Fonte | O que mostrou |
  |---|---|
  | Relatórios mensais do GitHub (12) | 64 de 65 ocorrências (98,5%) têm par no status; 47 de 64 pares (73,4%) batem início **e** duração em ±15 min; diferença mediana < 1 min. Mas os relatórios cobrem só 64 de 290 incidentes do status (22,1%) |
  | Issue de produção do GitLab (#20878, n = 1) | O status começou **517 min** depois do impacto e registrou 379 min, contra 871 min na issue |
  | Medição independente (The Register / *Missing GitHub Status Page*) | Com a mesma definição, nossa reconstrução fica a 1–3 pontos: 81,00% × 78,33% em abril/2026 |

- **Não é:** levantamento (survey), estudo de caso aprofundado, nem experimento; também **não é mineração de repositório** — nada de commits, issues ou PRs.
- **Em 30 segundos:** "É documental porque analisamos registros públicos das próprias empresas, e *ex post facto* porque os incidentes já tinham acontecido. Para não depender de uma fonte só, cruzamos com os relatórios mensais do GitHub, uma issue do GitLab e uma medição independente."

### 5. Tempo — longitudinal retrospectivo (com comparação transversal das durações)

- **Longitudinal:** a frequência foi analisada como **série de 12 meses**, e o teste principal (Wilcoxon) **pareia os meses** das duas plataformas. A série mostra meses atípicos (GitHub com 17 incidentes comparáveis em out/2026; GitLab com 13 em mar/2026 e out/2026).
- **Retrospectivo:** olhamos para trás, em registros já publicados; não acompanhamos incidentes enquanto aconteciam.
- **Decisão pendente da S01, resolvida:** a análise ficou **longitudinal na frequência** (meses pareados) e **transversal nas durações** (todos os incidentes do período como uma amostra para o Mann-Whitney). A classificação principal é longitudinal porque a janela de 12 meses e a série mensal são o desenho do estudo; a comparação das durações é um corte dentro dela.
- **Em 30 segundos:** "Longitudinal porque acompanhamos 12 meses e comparamos mês a mês; retrospectivo porque os dados já existiam. As durações foram comparadas juntando o período inteiro."

### 6. Controle — observacional

- **Por quê:** o grupo não manipulou nenhuma variável — não escolheu quando ocorrem incidentes nem sorteou tratamento. Não há grupo de controle nem aleatorização, então não é experimento nem quase-experimento.
- **O único controle possível foi de comparabilidade, e foi aplicado:**
  - mapa de **componentes equivalentes** (#99): só git, API, web, CI/CD, pacotes e Pages entram;
  - **mesma janela** fechada em UTC e **mesmas regras** de normalização e duração para as duas plataformas;
  - **sensibilidades** (sem retroativos, sem o maior incidente, por categoria com Holm).
- **O que ficou sem controle** (e impede causa): escala de uso (225 mi+ × 50 mi+ de contas), arquitetura, migração do GitHub para o Azure, política de publicação de cada empresa.
- **Em 30 segundos:** "Observacional porque só observamos o que as empresas publicaram, sem mexer em nada. O máximo que controlamos foi a régua: comparar só componentes equivalentes, na mesma janela e com as mesmas regras."

### 7. Nível de evidência — baixo a moderado (associação, não causa)

**Ponto de partida:** estudo observacional e documental fica acima de opinião e relato isolado, e abaixo de experimento controlado. Mostra **se existe diferença e de que tamanho**, não **por quê**.

**O que a triangulação mudou:**

| Achado da triangulação | Efeito no nível de evidência |
|---|---|
| GitHub: 98,5% das ocorrências dos relatórios estão no status e 73,4% dos pares batem em ±15 min | **Fortalece**: os horários do status do GitHub são confiáveis quando há segunda fonte |
| GitHub: os relatórios cobrem só 22,1% do status | **Enfraquece**: não há fonte que confirme a *contagem*; a frequência depende do que a empresa decide publicar |
| GitLab: 1 caso com o status começando 8,6 h depois do impacto | **Enfraquece** a duração do GitLab como medida de impacto, mas aponta para **subestimação**, isto é, a favor (não contra) a conclusão de H-R |
| Nossa reconstrução fica a 1–3 pontos da medição independente | **Fortalece**: o pipeline reproduz um resultado de terceiros |

**Por isso o nível fica diferente por hipótese:**

- **H-R (duração) — moderado.** Efeito médio (Cliff's δ = −0,46, IC −0,59 a −0,32), aparece no total, em todas as categorias testáveis (CI/CD, web, git) e em todas as sensibilidades executadas; a triangulação confirma os horários do GitHub; o viés conhecido do GitLab, se existir, aumentaria a diferença. Limite: incidentes do mesmo dia não são independentes (K3), o que pode deixar o p-valor otimista.
- **H-F (frequência) — baixo a moderado.** A razão de taxas é 1,56 (IC 1,24 a 2,05) e resiste às sensibilidades, mas: n = 12 meses; por categoria só CI/CD sobrevive ao Holm; e nenhuma fonte independente confirma a contagem. A diferença pode ser, em parte, **política de publicação** (ameaça C2). "O GitHub **publicou** mais" é seguro; "o GitHub **falha** mais" não é.
- **Duas sensibilidades não puderam ser executadas** (só `major`/`critical`; só componente publicado) porque o iCal do GitLab não traz esses campos: isso limita o nível de evidência da comparação por gravidade (Q3), que ficou só descritiva para o GitHub.

**Em 30 segundos:** "Baixo a moderado: mostra associação, não causa, porque é observacional e quem mede é a própria empresa. A triangulação confirmou os horários do GitHub, então a conclusão de duração é moderada. A de frequência é mais fraca, porque ninguém confirma a contagem e pode ser só o GitHub publicando mais."

## O que isso significa para as conclusões

1. Escrever "o GitHub **registrou/publicou** mais incidentes" e "os incidentes **publicados** do GitLab duram mais", nunca "o GitHub **é** menos confiável".
2. Toda diferença vem com a definição ao lado (o que a página de status mede), como em [disponibilidade.md](disponibilidade.md).
3. Generalização só para **GitHub.com e GitLab.com (SaaS)**, nos **componentes equivalentes**, entre **nov/2025 e out/2026** ([ameacas.md](ameacas.md), E1–E4; [impacto.md](impacto.md), "O que não é possível afirmar").
4. O impacto (#112) herda o nível de evidência: as horas por organização são exposição estimada, não horas perdidas medidas.

## Pendências da S01 — resolvidas

- [x] **Fonte de cada plataforma:** GitHub pelo histórico JSON do githubstatus.com (coletor automático); GitLab pelo iCal salvo à mão (robots.txt bloqueia `/pages/*`). Isso entrou em Procedimentos e Abordagem (classificação por título).
- [x] **Nível de evidência com a triangulação:** revisado acima, separado por hipótese.
- [x] **Longitudinal × transversal:** longitudinal na frequência (meses pareados), transversal nas durações; classificação principal longitudinal retrospectiva.
