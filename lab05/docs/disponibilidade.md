# Disponibilidade calculada × disponibilidade oficial

> Issue #111. Gerado por `lab05/code/etapas/06_disponibilidade.py` (comando único, sem internet). Tabela: `code/resultados/tabelas/disponibilidade.csv`. Gráfico: `code/resultados/figuras/disponibilidade.html`.

## A pergunta

Em abril de 2026, o GitHub esteve disponível **100%** do tempo ou **78%** do tempo? As duas respostas foram publicadas, e as duas estão certas dentro da própria definição. Este documento mostra que **"disponibilidade" depende de quem mede e de como mede**: é uma ameaça de construto ([ameacas.md](ameacas.md), C1 a C3) e um caso de Goodhart ([gqm.md](gqm.md#as-métricas-podem-ser-jogadas)).

## As fontes

| Fonte | O que é | Onde |
|---|---|---|
| **Oficial** | Uptime mensal de **cada componente** na página "Uptime History" do GitHub Status | `githubstatus.com/uptime/<componente>?page=N`, coletado em 2026-11-30 entre 00:19 e 00:22 UTC (56 páginas, 1 req/s, permitido pelo robots.txt) em `code/dados/brutos/github/uptime/` |
| **Independente** | *The Missing GitHub Status Page*, reconstruído do feed Atom do status | [mrshu.github.io/github-statuses](https://mrshu.github.io/github-statuses/); valores citados pelo [The Register, 12/06/2026](https://assets.theregister.com/2026/06/12/202615/) (Thomas Claburn): **78,33%** em abril, **93,86%** em maio e **88,39%** "for June so far" |
| **Calculada por nós** | A partir do `incidentes.csv` (#105), em cinco definições | `etapas/06_disponibilidade.py` |

Em todas as definições calculadas: `disponibilidade = 1 − minutos com incidente / minutos do mês`, **unindo** incidentes sobrepostos (o mesmo minuto não conta duas vezes) e cortando nas bordas do mês. Incidentes retroativos não entram, porque não têm horário de fim.

## As várias "disponibilidades" do mesmo mês (GitHub.com)

| Definição | O que conta como "fora do ar" | Abr/2026 | Mai/2026 | Jun/2026 | Ano (nov/25–out/26) |
|---|---|---:|---:|---:|---:|
| **Oficial, mediana dos 11 componentes** | Tempo em que o **componente** foi marcado como *major outage* (peso 1) ou *partial outage* (peso 0,3); *degraded performance* não conta | **100,00%** | 99,99% | 100,00% | — |
| Oficial, pior componente do mês | Idem | 99,56% (Pull Requests) | 99,59% (Pull Requests) | 99,83% (API) | 99,57% (Actions) |
| Oficial, Git Operations | Idem | 100,00% | 99,99% | 100,00% | 99,93% |
| Calculada: só git | Duração de qualquer incidente classificado como git | 100,00% | 99,47% | 100,00% | 99,50% |
| Calculada: só CI/CD | Duração de qualquer incidente de CI/CD | 97,65% | 97,79% | 99,72% | 98,02% |
| Calculada: só `major`/`critical` | Duração inteira dos incidentes `major`/`critical`, qualquer componente | 93,85% | 97,59% | 99,07% | 97,67% |
| Calculada: componentes equivalentes | Qualquer incidente das categorias comuns às duas plataformas | 89,24% | 96,41% | 98,78% | 96,19% |
| **Calculada: qualquer incidente** | Qualquer incidente não planejado, de qualquer componente, plataforma inteira | **81,00%** | 95,02% | 92,50% (86,76% até 12/06) | 92,12% |
| **Independente (The Register)** | Tempo sem manutenção com "merged windows", plataforma inteira | **78,33%** | 93,86% | 88,39% (até 12/06) | — |

No ano, a definição "qualquer incidente" soma **690 horas** com algum incidente aberto no GitHub. A definição oficial do componente mais estável (Packages) soma cerca de 2,5 h.

## Por que os números são tão diferentes

1. **Componente × plataforma inteira.** O número oficial é **por componente**. Um incidente no Copilot não derruba o uptime do Git Operations. As definições "qualquer incidente" e a independente juntam tudo: basta *um* componente com incidente para o minuto contar como indisponível. Com 11 componentes e incidentes quase diários, a plataforma inteira fica "fora" muito mais tempo que qualquer componente sozinho.
2. **Incidente aberto ≠ componente fora do ar.** O oficial usa o **estado que a equipe marca no componente**, que pode ficar "operacional" durante boa parte do incidente. As definições calculadas usam a duração do incidente, do primeiro registro público até a resolução, incluindo investigação e monitoramento.
3. **Peso por gravidade.** No oficial, *partial outage* vale 30% do tempo e *degraded performance* vale zero. Conferimos nos dados: `uptime = 1 − (major + 0,3·partial)/tempo do mês` em todas as 127 linhas componente × mês, com erro máximo de 10⁻¹⁶. Nas definições calculadas, qualquer incidente vale 100% enquanto estiver aberto.
4. **O que entra.** "Só `major`/`critical`" tira os incidentes `minor` (66% dos incidentes do GitHub). "Componentes equivalentes" tira Copilot, Codespaces, Webhooks e os incidentes sem componente.

## Nossa reconstrução × a independente

Com a mesma definição (qualquer incidente, janelas unidas, plataforma inteira), nossa reconstrução fica **a 1 a 3 pontos** da independente: 81,00% × 78,33% em abril, 95,02% × 93,86% em maio, 86,76% × 88,39% em 1–12 de junho. As diferenças que sobram são de método e são esperadas:

- **Início do incidente:** usamos o primeiro registro público, `min(created_at, started_at)`. O projeto independente reconstrói os horários a partir de cópias do feed Atom, e não documenta qual atualização marca o início e o fim.
- **Retroativos:** nossos cálculos deixam de fora 4 incidentes retroativos em maio e 2 em junho, que não têm horário de fim. Isso puxa a nossa disponibilidade para cima.
- **Corte de junho:** a matéria diz só "June so far". Usamos o horário de publicação (12/06 20:12 UTC); com 00:00 de 12/06, o nosso valor fica em 85,75%.
- **Contagem:** a matéria cita 12 incidentes em junho até a data; nós temos 11 que tocam o período.

Ou seja, **a diferença não é erro de nenhum dos lados**. Duas medições independentes chegam a ~80% em abril, e o número oficial é 100% porque mede outra coisa.

## O que isso significa para o estudo

- **Construto:** "disponibilidade" não é um atributo único do serviço; é o resultado de uma escolha de definição (unidade, o que conta como falha, peso). Nenhum número desta tabela deve ser apresentado sem a definição ao lado.
- **Goodhart e Campbell:** a definição oficial é a que tem consequência (é a que aparece para clientes), e é também a que depende de uma decisão humana, ou seja, de quando marcar o componente como fora do ar e com qual gravidade. Isso não indica fraude, mas mostra por que a métrica oficial pode ficar alta mesmo num mês com 27 incidentes.
- **McNamara:** nenhuma das definições mede quantos usuários foram afetados. Um incidente curto e global pesa menos que um longo e restrito.
- **Para a nossa comparação (H-F e H-R):** usamos frequência e duração dos incidentes publicados, sempre com a mesma regra para as duas plataformas. Assim não dependemos do uptime oficial, que só existe para o GitHub e mede outra coisa.

## E o GitLab?

O status.io do GitLab não tem página de uptime acessível a robôs (`/pages/*` está bloqueado no robots.txt), então **não há número oficial do GitLab** nesta comparação. As definições calculadas existem para as duas plataformas e estão no CSV. Com "qualquer incidente", o GitLab fica em **84,65%** no ano, contra **92,12%** do GitHub. Isso é coerente com H-R: o GitLab tem menos incidentes, mas mais longos. "Só `major`/`critical`" não existe para o GitLab, porque ele não publica impacto.
