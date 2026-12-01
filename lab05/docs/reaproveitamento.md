# Reaproveitamento dos laboratórios anteriores

> Entrega da issue #115. A tabela foi escrita para ser usada diretamente como slide.

## O que foi reaproveitado

| Lab | O que foi reaproveitado | Onde aparece no Lab05 |
|---|---|---|
| **Lab01** | Coleta automatizada, preservação dos dados e gestão visual por Kanban | Coletores em `code/coleta/`, respostas originais e manifestos em `code/dados/brutos/`, comando de coleta em `code/etapas/01_coletar.py` e trabalho dividido em issues no GitHub Projects. |
| **Lab02** | Protocolo explícito, definições operacionais e controle do procedimento para permitir repetição | Janela, fontes, ética e regras congeladas em [plano_coleta.md](plano_coleta.md); hipóteses e métricas em [gqm.md](gqm.md); semente 42 e plano estatístico prévio em [plano_analise.md](plano_analise.md). O desenho foi adaptado: aqui não há tratamento nem participantes, pois o estudo é observacional retrospectivo. |
| **Lab03** | Métricas DORA de falhas e recuperação aplicadas à operação | Frequência de incidentes como aproximação de falhas em `secao_4_frequencia.py`; duração como aproximação do tempo de recuperação e MTTR em `secao_5_recuperacao.py`; discussão dos limites dessas aproximações em [ameacas.md](ameacas.md). Lead time e frequência de deploy não foram usados porque a página de status não os mede. |
| **Lab04** | Escolha de testes segundo escala/distribuição, correção por múltiplas comparações, tamanho do efeito, comando único e dashboard modular | Wilcoxon, Mann-Whitney, Holm, Cliff's δ, razão de taxas e IC 95% em `code/etapas/05_testes.py`; pipeline em `code/run_all.py`; dashboard Streamlit em `code/dashboard.py` e `code/secoes/`. |

## O que é novo no Lab05

| Novidade | O que acrescenta | Onde aparece |
|---|---|---|
| **Páginas de status como fonte operacional** | Compara serviços SaaS reais durante 12 meses sem minerar repositórios e preserva o histórico publicado por cada fornecedor. | [plano_coleta.md](plano_coleta.md), `code/coleta/github.py`, `code/coleta/gitlab.py` e `code/dados/processados/incidentes.csv`. |
| **Mapa de componentes equivalentes** | Torna comparáveis taxonomias diferentes de GitHub e GitLab e explicita o que fica fora do escopo. | [componentes.md](componentes.md) e `code/dados/mapa_componentes.csv`. |
| **Triangulação** | Confronta a página de status com relatórios mensais do GitHub e uma issue de produção do GitLab, qualificando cobertura e duração. | [triangulacao.md](triangulacao.md), `code/etapas/04_triangulacao.py` e seção 6 do dashboard. |
| **Disponibilidade sob definições alternativas** | Mostra que o resultado muda conforme “indisponibilidade” significa qualquer incidente, impacto grave ou uptime oficial. | [disponibilidade.md](disponibilidade.md), `code/etapas/06_disponibilidade.py` e `resultados/figuras/disponibilidade.html`. |
| **Estimativa de impacto** | Traduz frequência e duração em horas de exposição por organização e jobs potencialmente afetados, com cenários e fontes. | [impacto.md](impacto.md), `code/etapas/07_impacto.py` e seção 7 do dashboard. |
| **Conclusão limitada pelas quatro validades** | Separa evidência estatística, interpretação para usuários e aquilo que o estudo não permite afirmar. | [conclusao.md](conclusao.md), [ameacas.md](ameacas.md) e seção 8 do dashboard. |

## Mensagem para a apresentação

O Lab05 não começou do zero: ele reuniu a automação e o Kanban do Lab01, o rigor de protocolo do
Lab02, as métricas operacionais do Lab03 e a análise estatística com dashboard do Lab04. A novidade
foi aplicar esse conjunto a dados reais de páginas de status, verificar a fonte por triangulação e
traduzir o efeito para a exposição de quem usa as plataformas.
