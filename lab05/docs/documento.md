# Confiabilidade operacional: GitHub.com × GitLab.com

> Documento final da issue #117. Formato: dashboard + relatório navegável. Todos os resultados
> abaixo foram regenerados a partir dos dados reais; o arquivo de exemplo não foi usado.

## Links da entrega

- **Repositório:** [GastonZinhow/lab-experimentacao-software](https://github.com/GastonZinhow/lab-experimentacao-software)
- **GitHub Projects:** [projetos do grupo](https://github.com/users/GastonZinhow/projects)
- **Dashboard:** [código no repositório](https://github.com/GastonZinhow/lab-experimentacao-software/blob/main/lab05/code/dashboard.py) · [execução local](http://localhost:8501), depois do comando indicado ao final

O grupo ainda não publicou o dashboard em hospedagem externa; por isso o link executável é local e
o repositório é a fonte pública permanente. Nenhum endereço público foi inventado para esta entrega.

## Resumo executivo

Em 12 meses, nos componentes equivalentes, o GitHub publicou **1,56 vez mais incidentes** que o
GitLab (134 × 86; IC 95% 1,24–2,05), mas os incidentes do GitLab duraram mais (medianas de **190,0
× 78,8 min**; Cliff's δ = −0,46). No cenário central, isso corresponde a 14,7 h/mês com incidente
aberto por organização no GitHub e 22,7 h/mês no GitLab. O estudo é observacional: compara o que
as páginas de status publicaram e não demonstra qual plataforma “falha mais”.

## 1. Software real, em operação e de alto impacto

O objeto são os serviços SaaS **GitHub.com e GitLab.com**, não seus repositórios. Ambos são serviços
reais, mantidos e usados em produção. Os fornecedores declaram mais de **225 milhões de
desenvolvedores e 4 milhões de organizações** no GitHub, e mais de **50 milhões de usuários
registrados e 100 mil organizações** no GitLab. Evidências, datas de acesso e a distinção entre
contas, usuários e organizações estão em [criterios.md](criterios.md).

## 2. Pergunta e caminho de pesquisa

**Pergunta:** GitHub.com e GitLab.com diferem na frequência de incidentes e no tempo de
recuperação, considerando apenas componentes equivalentes?

O estudo observacional retrospectivo cobre 01/11/2025 a 31/10/2026 (UTC). O grupo coletou os
históricos públicos, preservou as respostas brutas, normalizou os registros, mapeou seis categorias
comparáveis, descreveu frequência e duração, testou H-F e H-R, triangulou os dados e estimou impacto.
O desenho GQM, as definições operacionais e as hipóteses estão em [gqm.md](gqm.md); coleta e ética,
em [plano_coleta.md](plano_coleta.md); decisões estatísticas, em
[plano_analise.md](plano_analise.md).

## 3. Sete categorias da pesquisa

| Eixo exigido | Classificação final | Aplicação e justificativa neste estudo |
|---|---|---|
| **1. Natureza** | **Aplicada** | Responde à decisão prática de quem escolhe ou opera uma plataforma e traduz o resultado em horas mensais de exposição. |
| **2. Objetivos** | **Descritiva, com parte exploratória** | Descreve e compara frequência e duração; explorou limitações descobertas nas fontes. Não explica a causa. |
| **3. Abordagem** | **Quantitativa, com apoio qualitativo** | Conclusões vêm de contagens, durações, testes e efeitos. Leitura de títulos e relatórios apenas classifica e confere dados. |
| **4. Procedimentos** | **Pesquisa documental / dados de operação ex post facto, com triangulação** | Analisa registros públicos de fatos já ocorridos e confronta três tipos de fonte. Não é experimento, survey ou mineração de repositório. |
| **5. Tempo** | **Longitudinal retrospectivo**, com comparação transversal das durações | Frequência é uma série de 12 meses pareados; durações reúnem todos os incidentes do período. |
| **6. Controle** | **Observacional**, com controle apenas da comparabilidade | Nada foi manipulado; o grupo controlou janela, componentes, regras e sensibilidades. |
| **7. Nível de evidência** | **Baixo a moderado**: moderado para H-R e baixo a moderado para H-F | Mostra associação, não causa. H-R é robusta e parcialmente triangulada; H-F tem 12 meses e depende da política de publicação. |

A classificação completa, inclusive o que cada categoria **não** significa, está em
[categorias.md](categorias.md).

## 4. Conceitos de medição e experimentação aplicados

- **GQM:** objetivo → perguntas → métricas, com entidade, atributo, escala e procedimento de coleta.
- **Definição operacional:** incidente publicado, frequência mensal, duração e componentes
  equivalentes têm regras reproduzíveis.
- **Hipóteses e α:** H-F e H-R são bilaterais, com α = 0,05 e Holm entre testes confirmatórios.
- **Escala e distribuição:** Wilcoxon pareado para contagens mensais e Mann-Whitney para durações
  assimétricas; Welch no log e Poisson são sensibilidades/complementos.
- **Efeito e incerteza:** razão de taxas, Cliff's δ, diferença de medianas e IC 95%, não apenas
  p-valores.
- **Validade e ética:** ameaças de construto, interna, conclusão e externa; no máximo 1 req/s,
  sem dados pessoais e sem teste de carga.
- **Reprodutibilidade:** dados brutos versionados, semente 42 e comando único; processamento sem
  acesso à internet.

## 5. Reaproveitamento dos laboratórios anteriores

O Lab05 reuniu coleta automatizada e Kanban do Lab01; protocolo explícito do Lab02; frequência de
falhas e recuperação inspiradas em DORA do Lab03; e seleção de testes, comando único e dashboard do
Lab04. Páginas de status, mapa de componentes, triangulação, disponibilidade alternativa e estimativa
de impacto são contribuições novas. A tabela pronta para apresentação está em
[reaproveitamento.md](reaproveitamento.md).

## 6. Resultados

### H-F — frequência

Rejeitamos H₀-F: Wilcoxon W = 3,5; p = 0,006 após Holm. Nos componentes equivalentes, o GitHub
publicou 134 incidentes e o GitLab 86, razão de taxas **1,56** (IC 95% 1,24–2,05), ou 11,17 ×
7,17 incidentes/mês.

### H-R — recuperação

Rejeitamos H₀-R: Mann-Whitney U = 2.941; p < 0,001 após Holm. As medianas foram **78,8 min no
GitHub e 190,0 min no GitLab**; diferença GitHub − GitLab de −111,2 min (IC 95% −178,1 a −73,8)
e Cliff's δ = −0,46 (IC 95% −0,59 a −0,32), efeito médio.

As sensibilidades sem retroativos e sem o maior incidente preservaram as conclusões. Resultados por
componente são exploratórios. Tabelas completas: `code/resultados/tabelas/testes.md`.

## 7. Triangulação

Dos 65 eventos citados nos relatórios mensais do GitHub, 64 (98,5%) foram pareados com o status; 47
dos 64 (73,4%) concordaram em início e duração dentro de 15 min. Porém, os relatórios cobrem somente
22,1% dos 290 incidentes do status. No único caso GitLab triangulado, a issue de produção registrou
impacto 517 min antes do início no status. A triangulação aumenta a confiança em muitos horários do
GitHub, mas confirma que “duração do status” não é sempre “duração do impacto”. Detalhes em
[triangulacao.md](triangulacao.md).

## 8. Impacto para empresas e usuários

No cenário central, uma organização que usa os componentes equivalentes ficou exposta a **14,7
h/mês** de incidente aberto no GitHub e **22,7 h/mês** no GitLab. A frequência extra do GitHub
corresponde a 5,3 h/mês, enquanto a duração extra do GitLab corresponde a 13,3 h/mês. Para GitHub
Actions, o cenário estima 12,8 milhões de jobs potencialmente afetados por mês (0,34% dos jobs).

Essas estimativas combinam base medida, número público e suposição de cenário. Elas **não** são horas
de trabalho perdidas, custo em dinheiro ou quantidade comprovada de clientes afetados. Os três
cenários e todas as fontes estão em [impacto.md](impacto.md).

## 9. Ameaças à validade

- **Construto:** páginas refletem política editorial; duração mede comunicação; componente do
  GitLab é quase sempre inferido pelo título; impacto do GitLab não está no iCal.
- **Interna:** escala, arquitetura, política de publicação e migração do GitHub não foram
  controladas; nenhuma causa pode ser isolada.
- **Conclusão:** H-F tem 12 meses; cascatas geram dependência; comparações múltiplas e caudas longas
  exigem Holm, postos, IC e sensibilidades.
- **Externa:** só GitHub.com e GitLab.com, componentes comuns e a janela estudada; não se estende a
  self-managed, Dedicated, Enterprise Server, outros anos ou plataformas.

Tabela completa, evidências e riscos residuais: [ameacas.md](ameacas.md).

## 10. Conclusão e próximos passos

**O que o estudo mostrou?** O GitHub publicou mais incidentes comparáveis, mas os incidentes do
GitLab duraram mais; ambas as diferenças foram significativas e estáveis nas sensibilidades.

**O que isso significa para quem usa?** No cenário central, a duração maior do GitLab pesou mais
que a frequência maior do GitHub, resultando em 8,0 h/mês adicionais de exposição por organização.
Isso orienta contingência e gestão de risco, sem provar perda de produtividade ou superioridade
causal.

Trabalhos futuros devem medir os serviços externamente com no máximo 1 req/s, aplicar survey com
usuários, repetir a janela, usar bootstrap em blocos e ampliar a triangulação. A versão detalhada da
conclusão está em [conclusao.md](conclusao.md).

## Como reproduzir e navegar

Na raiz do repositório:

```bash
python lab05/code/run_all.py --verificar-reprodutibilidade
python -m streamlit run lab05/code/dashboard.py
```

O primeiro comando reconstrói e compara as saídas; o segundo abre as oito seções do dashboard.

### Conferência final de reprodutibilidade

Em **01/12/2026**, o repositório versionado foi extraído em uma pasta temporária, e foram removidos
antes da execução: `code/resultados/`, `incidentes.csv` e `resumo_coleta.json`. O comando único foi
então executado com `--verificar-reprodutibilidade`, usando somente os dados brutos reais em cache.

- as 7 etapas terminaram duas vezes sem acessar a rede (0 requisições);
- foram reconstruídos 423 incidentes reais: 290 do GitHub e 133 do GitLab;
- o recorte comparável voltou a conter 134 incidentes do GitHub e 86 do GitLab;
- as duas execuções produziram **390 arquivos determinísticos** na cópia limpa;
- o SHA-256 do `incidentes.csv` regenerado foi
  `0CA7AF2778A0DA2E652EEA1B5A742D96C8B5054FE8B9014D07E01B98400DE474`, idêntico ao arquivo
  versionado.

A diferença para a contagem de 392 em uma execução sobre a árvore existente são os dois `.gitkeep`
removidos junto com as pastas de saída; eles não são resultados científicos.
