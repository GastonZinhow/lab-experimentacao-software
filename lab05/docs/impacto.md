# Impacto para usuários e empresas

> Issue #112. Números gerados por `lab05/code/etapas/07_impacto.py` (comando único, sem internet). Tabelas: `code/resultados/tabelas/impacto_cenarios.csv` (estimativas) e `code/resultados/tabelas/impacto_fontes.csv` (todo número usado, com tipo, fonte e data de acesso). Gráfico: `code/resultados/figuras/impacto.html`. Dashboard: seção 7.

## A pergunta

Os testes mostraram duas coisas ([testes.md](../code/resultados/tabelas/testes.md)):

- **H-F:** nos componentes equivalentes, o GitHub **publicou 1,56 vez mais incidentes** que o GitLab (IC 95% 1,24 a 2,05);
- **H-R:** os incidentes do GitLab **duram mais** (mediana 190,0 × 78,8 min; Cliff's δ = −0,46, efeito médio).

As duas diferenças puxam em sentidos opostos. **O que isso significa para quem usa cada plataforma?** Mais incidentes curtos ou menos incidentes longos?

## Como a conta é feita

Toda estimativa tem três partes, e cada uma vem de um lugar diferente:

```text
impacto = base medida (nossos dados) × número público (com fonte) × suposição (cenário)
```

### 1. Base medida (dos nossos dados, componentes equivalentes)

| Medida | GitHub.com | GitLab.com | De onde |
|---|---:|---:|---|
| Incidentes publicados no ano | 134 | 86 | `incidentes.csv` |
| Incidentes por mês (média) | 11,17 | 7,17 | idem |
| Q1 da duração | 40,0 min | 98,1 min | idem |
| Mediana da duração | 78,8 min | 190,0 min | idem |
| Horas por mês com algum incidente aberto (janelas unidas) | 27,8 h | 63,5 h | idem, mesma regra da etapa 06 |
| Só CI/CD: incidentes por mês | 6,58 | 3,08 | idem |
| Só CI/CD: mediana da duração | 80,2 min | 162,7 min | idem |
| Só CI/CD: horas por mês com incidente aberto | 14,4 h | 22,1 h | idem |

### 2. Números públicos (todos de [criterios.md](criterios.md), acesso em 19/11/2026)

| Número | Valor | Fonte |
|---|---:|---|
| Organizações no GitHub | 4 mi+ | [About GitHub](https://github.com/about) |
| Desenvolvedores no GitHub (contas) | 225 mi+ | [About GitHub](https://github.com/about) |
| Jobs do GitHub Actions de 01/10/2025 a 30/09/2026 | 45,4 bi | [Octoverse 2026](https://github.blog/news-insights/octoverse/octoverse-commits-pushes-reach-new-highs-in-2026-as-developers-build-with-agents/) |
| Organizações que usam GitLab (inclui self-managed) | 100 mil+ | [GitLab by the numbers](https://about.gitlab.com/jobs/) |
| Usuários registrados no GitLab | 50 mi+ | [About GitLab](https://about.gitlab.com/company/) |
| Workflows afetados no incidente de Actions de 09/11/2026 | 28% em média, pico de 65% | [GitHub Status](https://www.githubstatus.com/incidents/tp8cghg7tlc4) |

Os "+" são pisos declarados pelo fornecedor; usamos o próprio piso. O GitLab **não publica** quantos pipelines ou jobs roda no GitLab.com, então o impacto em CI só é estimável para o GitHub.

### 3. Suposições: três cenários

| Cenário | Horas de incidente por mês, para uma organização | Fração de quem é afetado durante o incidente | Por quê |
|---|---|---|---|
| **Otimista** | incidentes/mês × **Q1** da duração | **5%** | Suposição do grupo, **sem fonte**: a maioria dos incidentes é `minor` (66% no GitHub) e atinge uma parte pequena dos clientes |
| **Central** | incidentes/mês × **mediana** da duração | **28%** | Média de workflows afetados num incidente real e documentado (Actions, 09/11/2026) |
| **Pessimista** | **todas** as horas com incidente aberto (janelas unidas, inclusive incidentes longos em *monitoring*) | **65%** | Pico de workflows afetados no mesmo incidente |

Outras suposições, iguais nos três cenários:

- **S1.** A organização usa todos os componentes equivalentes (git, API, web, CI/CD, pacotes, Pages). Quem usa só git e CI/CD fica mais perto da linha "só CI/CD".
- **S2.** A fração afetada, medida num incidente do GitHub, vale também para o GitLab.
- **S3.** Os 45,4 bi de jobs se distribuem por igual nas 8.760 horas do ano (≈ 5,2 mi de jobs por hora). Na prática há picos em horário comercial, o que pode subir ou baixar o número conforme a hora dos incidentes.
- **S4.** O período do Octoverse (out/2025 a set/2026) é tratado como igual à janela do estudo (nov/2025 a out/2026); 11 dos 12 meses coincidem.
- **S5.** Incidentes retroativos (sem duração) têm a mesma duração típica dos demais nos cenários otimista e central; no pessimista eles ficam de fora (não têm horário de fim).

## Resultados

### Para uma organização (sem depender de número público)

| Horas por mês com incidente aberto | Otimista | Central | Pessimista |
|---|---:|---:|---:|
| GitHub.com, componentes equivalentes | 7,4 h | **14,7 h** | 27,8 h |
| GitLab.com, componentes equivalentes | 11,7 h | **22,7 h** | 63,5 h |
| **Diferença GitLab − GitHub** | +4,3 h | **+8,0 h** | +35,7 h |
| GitHub.com, só CI/CD | 4,6 h | 8,8 h | 14,4 h |
| GitLab.com, só CI/CD | 5,0 h | 8,4 h | 22,1 h |

Em todos os cenários, **uma organização no GitLab passa mais horas por mês com incidente aberto** do que uma no GitHub, mesmo com menos incidentes. A diferença de duração (H-R) pesa mais que a de frequência (H-F). No cenário central:

- os **4 incidentes a mais por mês do GitHub** (H-F) custam (11,17 − 7,17) × 78,8 min ≈ **5,3 h/mês**;
- os **incidentes mais longos do GitLab** (H-R) custam 7,17 × (190,0 − 78,8) min ≈ **13,3 h/mês**.

Em CI/CD as duas plataformas ficam **praticamente empatadas** no cenário central (8,8 × 8,4 h): o GitHub tem o dobro de incidentes de CI/CD, e o GitLab, a mediana duas vezes maior.

### Na escala de cada plataforma

| Estimativa | Otimista | Central | Pessimista |
|---|---:|---:|---:|
| GitHub: horas-organização afetadas por mês (4 mi de organizações) | 1,5 mi | **16,4 mi** | 72,3 mi |
| GitLab: horas-organização afetadas por mês (100 mil organizações) | 58,6 mil | **635,4 mil** | 4,1 mi |
| GitLab: horas-organização a mais por mês em relação ao GitHub | 21,4 mil | **224,9 mil** | 2,3 mi |
| GitHub Actions: jobs potencialmente afetados por mês | 1,2 mi | **12,8 mi** | 48,7 mi |
| GitHub Actions: % dos jobs do mês | 0,03% | **0,34%** | 1,29% |
| GitLab CI: jobs potencialmente afetados | não estimável | não estimável | não estimável |

## Em uma frase (cenário central)

- **Por organização:** "Uma equipe que usa os componentes equivalentes passou, em média, **14,7 h por mês** com algum incidente aberto no GitHub.com e **22,7 h** no GitLab.com: o GitLab teve menos incidentes, mas cada um durou mais, e isso pesou mais (13,3 h × 5,3 h)." *(fonte: `incidentes.csv`)*
- **GitHub:** "Com **4 mi de organizações** ([About GitHub](https://github.com/about), acesso em 19/11/2026) e **28%** delas afetadas em cada incidente ([GitHub Status, 09/11/2026](https://www.githubstatus.com/incidents/tp8cghg7tlc4)), as 14,7 h/mês equivalem a **16,4 mi de horas-organização por mês** com algum serviço usado em incidente."
- **GitHub Actions:** "Com **45,4 bi de jobs por ano** ([Octoverse 2026](https://github.blog/news-insights/octoverse/octoverse-commits-pushes-reach-new-highs-in-2026-as-developers-build-with-agents/), acesso em 19/11/2026), ou cerca de 5,2 mi por hora, as **8,8 h/mês** de incidente de CI/CD equivalem a **12,8 mi de jobs potencialmente afetados por mês** (0,34% dos jobs)."
- **GitLab:** "Com **100 mil organizações** ([GitLab by the numbers](https://about.gitlab.com/jobs/), acesso em 19/11/2026), as 22,7 h/mês equivalem a **635,4 mil horas-organização por mês**; as 8,0 h a mais por organização em relação ao GitHub somam **224,9 mil horas-organização por mês**."

**Leitura:** em números absolutos, o GitHub afeta muito mais gente porque a base é 40 vezes maior. Para **uma organização** escolhendo plataforma, a pergunta certa é a primeira frase, e nela o GitHub fica à frente: mais incidentes, porém mais curtos.

## O que não é possível afirmar (validade externa e de construto)

1. **Não são horas de trabalho perdidas.** São horas de *exposição*: um serviço usado pela organização estava em incidente. Durante um incidente, as pessoas fazem outra coisa, tentam de novo ou nem percebem. Não sabemos quantas horas de trabalho foram de fato perdidas.
2. **Não é custo em dinheiro.** Não há número público do valor da hora de cada organização.
3. **Os números de escala são do fornecedor e não são comparáveis entre si.** "Desenvolvedores" (GitHub), "usuários registrados" (GitLab) e "organizações" medem coisas diferentes; conta registrada não é pessoa ativa. As 100 mil organizações do GitLab incluem instalações self-managed, que **não aparecem** no status do GitLab.com: o número do GitLab é um teto. Por isso não convertemos para "horas-desenvolvedor".
4. **A fração afetada vem de um único incidente** (Actions, GitHub) e foi aplicada às duas plataformas (S2). Os incidentes do GitLab podem atingir frações bem diferentes, e o iCal do GitLab não publica impacto para conferir (ameaça C6).
5. **A duração mede comunicação, não impacto** (ameaça C3). No caso #20878 do GitLab, o status começou 8,6 h depois do impacto descrito na issue de produção, o que sugere que as horas do GitLab podem estar **subestimadas**. Na direção oposta, incidentes deixados abertos em *monitoring* (C4: 14 incidentes do GitLab com mais de 24 h) inflam o cenário **pessimista**, que é por isso um teto.
6. **CI do GitLab não é estimável**: não há número público de pipelines ou jobs do GitLab.com.
7. **Validade externa.** Os números valem para **GitHub.com e GitLab.com (SaaS)**, nos **componentes equivalentes**, entre **nov/2025 e out/2026**. Não valem para GitHub Enterprise Server, GitLab self-managed ou Dedicated, para outros anos (2026 foi atípico para o GitHub, com a migração para o Azure) nem para outras plataformas (Bitbucket, Azure DevOps).
8. **Sem causa.** O estudo é observacional ([categorias.md](categorias.md)). "O GitHub publicou mais incidentes" não é "o GitHub falha mais"; parte da diferença pode ser política de publicação (ameaça C2).
9. **Incerteza estatística não propagada.** Os cenários variam as suposições; a incerteza dos testes (IC da razão de taxas 1,24 a 2,05 e da diferença de medianas −178 a −74 min) não foi somada às estimativas. O intervalo otimista–pessimista é bem mais largo que esses ICs, então ele domina a incerteza.
