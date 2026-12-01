# Conclusões e limitações

> Entrega da issue #114. Esta conclusão responde somente pelo recorte comparável das páginas de
> status de GitHub.com e GitLab.com, entre 01/11/2025 e 31/10/2026 (UTC).

## Resposta à pergunta de pesquisa em uma frase

Entre novembro de 2025 e outubro de 2026, nos componentes equivalentes, o GitHub publicou **1,56
vez mais incidentes** que o GitLab (134 contra 86; IC 95% 1,24 a 2,05), porém os incidentes do
GitLab foram mais longos (medianas de **190,0 contra 78,8 minutos**; Cliff's δ = −0,46, efeito
médio).

O resultado descreve **incidentes publicados**. Ele não demonstra que uma plataforma falha mais
nem explica a causa das diferenças.

## Resposta para cada hipótese

### H-F — frequência

Rejeitamos H₀-F. O Wilcoxon pareado pelos 12 meses resultou em W = 3,5 e p = 0,006 após correção
de Holm. Nos componentes equivalentes, foram publicados 134 incidentes do GitHub e 86 do GitLab,
uma razão de taxas GitHub/GitLab de **1,56** (IC 95% 1,24 a 2,05). Em termos descritivos, são
11,17 contra 7,17 incidentes por mês.

### H-R — tempo de recuperação

Rejeitamos H₀-R. O Mann-Whitney resultou em U = 2.941 e p < 0,001 após Holm. Os incidentes do
GitLab tendem a durar mais: mediana de **190,0 min**, contra **78,8 min** no GitHub; diferença
GitHub − GitLab de −111,2 min (IC 95% −178,1 a −73,8) e Cliff's δ = −0,46 (IC 95% −0,59 a
−0,32), efeito médio. A sensibilidade sem o maior incidente preservou a conclusão.

## O que isso significa para quem usa o software?

As diferenças atuam em sentidos opostos: o GitHub publicou mais incidentes, mas os do GitLab
duraram mais. No cenário central da [estimativa de impacto](impacto.md), uma organização que usa
todos os componentes equivalentes passou, em média, **14,7 horas por mês** com algum incidente
aberto no GitHub.com e **22,7 horas por mês** no GitLab.com. A duração maior do GitLab pesou mais
que os quatro incidentes mensais adicionais do GitHub.

Essas são horas de **exposição**: um serviço usado pela organização estava marcado como incidente.
Não são horas de trabalho perdidas, custo financeiro ou prova de que todas as organizações foram
afetadas. Em números absolutos, a base pública do GitHub é muito maior e, por isso, um incidente
pode alcançar mais organizações; para a decisão de uma única equipe, o recorte por organização é
mais informativo.

## Limitações ligadas às ameaças à validade

| Tipo | Limitação com evidência | Consequência para a conclusão | Mitigação aplicada |
|---|---|---|---|
| Construto | A página de status contém o que a empresa decide publicar. Relatórios mensais do GitHub cobrem só 64 de 290 eventos do status (22,1%). | Frequência publicada não é frequência real de falhas. | Mesma regra para as duas plataformas, linguagem de “incidentes publicados” e triangulação. |
| Construto | “Duração” é a janela de comunicação. No caso GitLab #20878, o status começou 517 min após o impacto relatado. | A duração pode subestimar ou superestimar o impacto percebido. | Mediana, testes de postos e triangulação sem reescrever os dados. |
| Construto | 95% dos incidentes do GitLab foram classificados por regras sobre o título; o iCal não informa impacto. | Categorias com poucos casos e gravidade entre plataformas são frágeis. | Regras versionadas; conclusão principal no total comparável; categorias tratadas como exploratórias. |
| Interna | Política de publicação, escala, arquitetura, equipes e migração do GitHub para Azure não foram controladas. | Não é possível atribuir a diferença à qualidade de uma plataforma. | Estudo declarado observacional, série mensal e nenhuma afirmação causal. |
| Conclusão | H-F usa apenas 12 meses pareados; incidentes em cascata não são plenamente independentes. | P-valores podem ser instáveis ou otimistas. | Holm, IC 95%, Wilcoxon por mês, testes de postos e análises de sensibilidade. |
| Externa | Um ano, dois SaaS e somente componentes comuns. | Não generaliza para Enterprise Server, self-managed/Dedicated, outros anos ou plataformas. | Escopo e janela sempre declarados. |

O inventário completo e o risco residual de cada ameaça estão em [ameacas.md](ameacas.md).

## Trabalhos futuros

1. **Medição externa:** observar disponibilidade e latência como usuário comum durante 12 meses,
   com no máximo 1 requisição por segundo, respeitando termos de uso e sem teste de carga. Isso
   cria uma medida independente das políticas editoriais das páginas de status.
2. **Survey com usuários:** perguntar se o incidente foi percebido, quanto tempo interrompeu o
   trabalho, quais estratégias de contorno foram usadas e qual custo foi percebido. Isso distingue
   exposição de perda real de produtividade.
3. **Replicação temporal:** repetir o protocolo em outra janela, sobretudo após a migração de
   infraestrutura do GitHub, para verificar se o efeito persiste.
4. **Dependência temporal:** usar bootstrap por blocos de dia ou semana e agrupar incidentes que
   compartilham causa, reduzindo a dependência entre observações.
5. **Triangulação ampliada:** incluir monitoramento externo e uma amostra maior de post-mortems e
   issues de produção do GitLab, com critérios de pareamento definidos antes da coleta.

## Respostas finais

**O que o estudo mostrou?** O GitHub publicou mais incidentes nos componentes equivalentes, mas os
incidentes do GitLab duraram mais; ambas as diferenças foram estatisticamente significativas e
resistiram às sensibilidades executáveis.

**O que isso significa para quem usa esse software?** No cenário central, a duração maior pesou
mais que a frequência: uma organização ficou exposta a cerca de 14,7 h/mês de incidente no GitHub
e 22,7 h/mês no GitLab. O número orienta gestão de risco e planos de contingência, mas não mede
horas de trabalho perdidas, dinheiro ou causalidade.
